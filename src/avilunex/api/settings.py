"""Local server configuration. Runtime is chosen at startup."""

import json
from pathlib import Path

from pydantic import BaseModel, Field

from avilunex.inference.backend import RUNTIME
from avilunex.repository import ROOT


class Settings(BaseModel):
    storage: Path
    origins: list[str]
    max_image_bytes: int = Field(gt=0)
    max_video_bytes: int = Field(gt=0)
    max_pixels: int = Field(gt=0, le=24_000_000)
    max_video_seconds: float = Field(gt=0, allow_inf_nan=False)
    max_frames: int = Field(gt=0)
    max_samples: int = Field(gt=0)
    max_job_seconds: float = Field(gt=0, allow_inf_nan=False)
    queue_capacity: int = Field(gt=0)
    quota_bytes: int = Field(gt=0)
    retention_seconds: int = Field(gt=0)
    max_video_fps: float = Field(default=5, ge=0.5, le=5)
    cleanup_interval_seconds: int | None = Field(default=None, gt=0)

    @classmethod
    def load(cls, profile: str = "local") -> "Settings":
        name = "portfolio.yaml" if profile == "portfolio" else "default.yaml"
        return cls(**json.loads((ROOT / "configs/api" / name).read_text(encoding="utf-8")))


def runtime_defaults(device: str | None = None) -> dict:
    config = json.loads(RUNTIME.read_text(encoding="utf-8"))
    if device is None:
        return config["default"]
    return {"backend": config["profiles"][device], "device": device}
