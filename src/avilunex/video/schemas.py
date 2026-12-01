"""Settings for offline video analysis."""

import json
from dataclasses import dataclass
from math import isfinite
from pathlib import Path

PRESETS = {"eco": 0.5, "standard": 2.0, "detailed": 5.0, "full": None}


@dataclass(frozen=True)
class VideoSettings:
    analysis_fps: float | None = 2.0
    rolling_window: int = 5
    overlay: str = "grid"
    include_detections: bool = False

    def __post_init__(self) -> None:
        if self.analysis_fps is not None and (
            not isfinite(self.analysis_fps) or not 0.001 <= self.analysis_fps <= 1000
        ):
            raise ValueError("Analysis FPS must be finite and between 0.001 and 1000")
        if type(self.rolling_window) is not int or not 1 <= self.rolling_window <= 10000:
            raise ValueError("Rolling window must be an integer from 1 to 10000")
        if self.overlay not in {"boxes", "grid", "density", "none"}:
            raise ValueError("Overlay must be boxes, grid, density or none")
        if type(self.include_detections) is not bool:
            raise ValueError("include_detections must be boolean")

    @classmethod
    def load(cls, path: Path) -> "VideoSettings":
        return cls(**json.loads(path.read_text(encoding="utf-8")))
