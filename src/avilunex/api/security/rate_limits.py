"""Fixed-window quotas shared by requests in one API process."""

from math import ceil
from threading import Lock
from time import monotonic


class RateLimits:
    def __init__(self) -> None:
        self.windows: dict[str, tuple[int, float]] = {}
        self.lock = Lock()

    def retry_after(self, *limits: tuple[str, int, int]) -> int:
        now = monotonic()
        with self.lock:
            for key, (_, end) in list(self.windows.items()):
                if end <= now:
                    del self.windows[key]
            for key, maximum, _ in limits:
                count, end = self.windows.get(key, (0, now))
                if count >= maximum:
                    return max(1, ceil(end - now))
            for key, _, period in limits:
                count, end = self.windows.get(key, (0, now + period))
                self.windows[key] = count + 1, end
            return 0
