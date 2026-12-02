"""Local FastAPI app with bounded multipart handling and a lifespan-owned runtime."""

import logging
from collections.abc import Callable
from contextlib import asynccontextmanager
from threading import BoundedSemaphore

from fastapi import FastAPI
from fastapi.concurrency import run_in_threadpool
from starlette.datastructures import Headers
from starlette.formparsers import MultiPartException
from starlette.middleware.cors import CORSMiddleware
from starlette.middleware.trustedhost import TrustedHostMiddleware
from starlette.types import ASGIApp, Receive, Scope, Send

from avilunex.analytics.engine import Engine, ImageDetector
from avilunex.analytics.schemas import Settings as AnalyticsSettings
from avilunex.api.dependencies import LockedDetector
from avilunex.api.errors import error_response, register_errors
from avilunex.api.routes import health, images, jobs, models, videos
from avilunex.api.security.authentication import DemoAccess
from avilunex.api.services.job_service import Jobs
from avilunex.api.settings import Settings, runtime_defaults
from avilunex.inference.backend import create_detector
from avilunex.repository import ROOT

LOG = logging.getLogger(__name__)


class UploadLimits:
    def __init__(self, app: ASGIApp, settings: Settings) -> None:
        self.app = app
        self.settings = settings
        self.slots = BoundedSemaphore(2)

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        limits = {
            "/api/v1/analyze/image": self.settings.max_image_bytes,
            "/api/v1/analyze/video": self.settings.max_video_bytes,
        }
        path = scope.get("path", "").rstrip("/")
        if scope["type"] != "http" or scope["method"] != "POST":
            await self.app(scope, receive, send)
            return
        headers = Headers(scope=scope)
        if headers.get("origin") and headers["origin"] not in self.settings.origins:
            await error_response(403, "Origin is not permitted")(scope, receive, send)
            return
        if path not in limits:
            await self.app(scope, receive, send)
            return
        if not headers.get("content-type", "").lower().startswith("multipart/form-data"):
            await error_response(415, "Expected multipart/form-data")(scope, receive, send)
            return
        maximum = limits[path] + 65536
        declared = headers.get("content-length")
        if declared is not None and (not declared.isdecimal() or int(declared) > maximum):
            await error_response(413, "Upload too large")(scope, receive, send)
            return
        if not self.slots.acquire(blocking=False):
            await error_response(503, "Upload capacity reached")(scope, receive, send)
            return
        consumed = 0

        async def bounded_receive():
            nonlocal consumed
            message = await receive()
            consumed += len(message.get("body", b""))
            if consumed > maximum:
                raise MultiPartException("Upload too large")
            return message

        try:
            await self.app(scope, bounded_receive, send)
        finally:
            self.slots.release()


def create_app(
    settings: Settings | None = None,
    detector_factory: Callable[[], ImageDetector] | None = None,
    *,
    demo: tuple[str, str] | None = None,
) -> FastAPI:
    settings = settings or Settings.load("portfolio" if demo is not None else "local")
    if demo is not None:
        settings = settings.model_copy(update={"origins": [demo[0]]})
    config = runtime_defaults()
    if "*" in settings.origins:
        raise ValueError("Wildcard CORS origins are not allowed")

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        app.state.jobs = None
        try:
            detector = await run_in_threadpool(
                detector_factory or (lambda: create_detector(**config))
            )
            analytics = Engine(
                LockedDetector(detector),
                AnalyticsSettings.load(ROOT / "configs/analytics/default.yaml"),
            )
            app.state.jobs = Jobs(analytics, settings)
        except Exception:
            LOG.exception("Inference startup failed")
        try:
            yield
        finally:
            if app.state.jobs is not None:
                await run_in_threadpool(app.state.jobs.close)

    app = FastAPI(title="Avilunex Local API", version="1.0", lifespan=lifespan)
    app.state.jobs = None
    register_errors(app)
    app.add_middleware(UploadLimits, settings=settings)
    if demo is not None:
        app.add_middleware(DemoAccess, origin=demo[0], code=demo[1])
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[] if demo is not None else settings.origins,
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type"],
    )
    app.add_middleware(
        TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1", "testserver"]
    )
    app.include_router(health.router)
    for routes in (models, images, videos, jobs):
        app.include_router(routes.router, prefix="/api/v1")
    return app
