"""Bounded in-process sessions holding token hashes only."""

from hashlib import sha256
from secrets import token_urlsafe
from threading import Lock
from time import monotonic
from uuid import uuid4


class Sessions:
    def __init__(self, lifetime: int = 1800, capacity: int = 128) -> None:
        self.lifetime = lifetime
        self.capacity = capacity
        self.records: dict[str, tuple[str, float]] = {}
        self.lock = Lock()

    def _prune(self, now: float) -> None:
        for key, (_, expires) in list(self.records.items()):
            if expires <= now:
                del self.records[key]

    @staticmethod
    def _key(token: str) -> str:
        return sha256(token.encode()).hexdigest()

    def issue(self, previous: str = "") -> str | None:
        now = monotonic()
        with self.lock:
            self._prune(now)
            self.records.pop(self._key(previous), None)
            if len(self.records) >= self.capacity:
                return None
            token = token_urlsafe(32)
            self.records[self._key(token)] = (uuid4().hex, now + self.lifetime)
            return token

    def identify(self, token: str) -> str | None:
        with self.lock:
            self._prune(monotonic())
            record = self.records.get(self._key(token))
            return record[0] if record else None

    def revoke(self, token: str) -> None:
        with self.lock:
            self.records.pop(self._key(token), None)
