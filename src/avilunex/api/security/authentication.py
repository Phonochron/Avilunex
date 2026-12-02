"""Same-origin protected demo access and submission quotas."""

import json
from hashlib import sha256
from hmac import compare_digest
from urllib.parse import urlsplit

from starlette.requests import ClientDisconnect, Request
from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from avilunex.api.errors import error_response
from avilunex.api.security.rate_limits import RateLimits
from avilunex.api.security.sessions import Sessions

PREFIX = "/api/v1"
DEMO = PREFIX + "/demo"
PUBLIC = {PREFIX + "/model", PREFIX + "/benchmarks"}
COOKIE = "avilunex_demo"


class DemoAccess:
    def __init__(self, app: ASGIApp, origin: str, code: str) -> None:
        self.app = app
        parsed = urlsplit(origin)
        if (
            parsed.scheme not in {"https", "http"}
            or not parsed.hostname
            or parsed.username
            or parsed.password
            or origin != f"{parsed.scheme}://{parsed.netloc}"
            or (parsed.scheme == "http" and parsed.hostname not in {"127.0.0.1", "localhost"})
            or len(code) < 20
        ):
            raise ValueError(
                "Configure a trusted origin and a random demo access code of 20+ characters"
            )
        self.origin = origin
        self.secure = parsed.scheme == "https"
        self.code_hash = sha256(code.encode()).digest()
        self.sessions = Sessions()
        self.limits = RateLimits()

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        path = scope.get("path", "").rstrip("/")
        if scope["type"] != "http" or not path.startswith(PREFIX + "/"):
            await self.app(scope, receive, send)
            return
        if path in PUBLIC and scope["method"] in {"GET", "HEAD"}:
            await self.app(scope, receive, send)
            return
        request = Request(scope, receive)

        async def private(message: Message) -> None:
            if message["type"] == "http.response.start":
                headers = [(k, v) for k, v in message["headers"] if k.lower() != b"cache-control"]
                message["headers"] = [*headers, (b"cache-control", b"private, no-store")]
            await send(message)

        if request.method not in {"GET", "HEAD"} and (
            request.headers.get("origin") != self.origin
            or request.headers.get("x-avilunex-csrf") != "1"
        ):
            await error_response(403, "Request origin or CSRF header rejected")(
                scope, receive, private
            )
            return
        token = request.cookies.get(COOKIE, "")
        identity = self.sessions.identify(token)
        if path == DEMO:
            response = await self.access(request, token, identity)
            await response(scope, receive, private)
            return
        if identity is None:
            await error_response(401, "Demo access required")(scope, receive, private)
            return
        if request.method == "POST" and path in {
            PREFIX + "/analyze/image",
            PREFIX + "/analyze/video",
        }:
            image = path.endswith("/image")
            kind = "image" if image else "video"
            seconds = self.limits.retry_after(
                (f"{kind}:{identity}", 10 if image else 2, 3600),
                (f"{kind}:global", 40 if image else 8, 3600),
            )
            if seconds:
                await self.throttled(seconds)(scope, receive, private)
                return
        scope.setdefault("state", {})["owner"] = identity
        await self.app(scope, receive, private)

    @staticmethod
    def throttled(seconds: int) -> JSONResponse:
        response = error_response(429, "Demo request limit reached. Try again later.")
        response.headers["Retry-After"] = str(seconds)
        return response

    async def access(self, request: Request, token: str, identity: str | None) -> JSONResponse:
        if request.method == "GET":
            if identity is None:
                return JSONResponse({"authenticated": False})
            return JSONResponse({"authenticated": True, "revision": identity})
        if request.method == "DELETE":
            self.sessions.revoke(token)
            response = JSONResponse({"authenticated": False})
            response.delete_cookie(COOKIE, secure=self.secure, httponly=True, samesite="strict")
            return response
        if request.method != "POST":
            return error_response(405, "Method not allowed")
        seconds = self.limits.retry_after(("login:global", 8, 300))
        if seconds:
            return self.throttled(seconds)
        body = bytearray()
        try:
            async for chunk in request.stream():
                if len(body) + len(chunk) > 1024:
                    return error_response(413, "Demo access payload too large")
                body.extend(chunk)
            code = json.loads(body).get("code")
            valid = isinstance(code, str) and compare_digest(
                self.code_hash, sha256(code.encode()).digest()
            )
        except (ValueError, AttributeError, ClientDisconnect):
            valid = False
        if not valid:
            return error_response(401, "Invalid demo access code")
        new = self.sessions.issue(token)
        if new is None:
            return self.throttled(60)
        response = JSONResponse({"authenticated": True, "revision": self.sessions.identify(new)})
        response.set_cookie(
            COOKIE,
            new,
            max_age=self.sessions.lifetime,
            httponly=True,
            secure=self.secure,
            samesite="strict",
        )
        return response
