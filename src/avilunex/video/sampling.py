"""Select the first frame at or after each time slot."""

from math import floor


class Sampler:
    def __init__(self, fps: float | None) -> None:
        self.fps = fps
        self.origin = None
        self.slot = -1

    def select(self, timestamp: float) -> bool:
        if self.fps is None:
            return True
        if self.origin is None:
            self.origin = timestamp
        slot = floor((timestamp - self.origin) * self.fps + 1e-9)
        if slot <= self.slot:
            return False
        self.slot = slot
        return True
