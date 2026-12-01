"""Public job and service envelopes."""

from typing import Literal

from pydantic import BaseModel, ConfigDict

JobStatus = Literal["QUEUED", "RUNNING", "SUCCEEDED", "PARTIAL", "FAILED", "CANCELLED"]


class Job(BaseModel):
    schema_version: Literal["1.0"] = "1.0"
    id: str
    kind: Literal["image", "video"]
    status: JobStatus
    analyzed_frames: int
    progress: float | None
    reason: str | None
    created_at: float
    updated_at: float
    status_url: str
    result_url: str


class ImageAnalysis(BaseModel):
    model_config = ConfigDict(extra="allow")

    schema_version: Literal["1.0"]
    job_id: str
    status: Literal["OK"]
    model_id: str
    device: str
    image: dict[str, int]
    exif_orientation: int | None = None
    detections: list[dict]
    counting: dict
    grid: dict
    density: dict
    concentration: dict
    durations_ms: dict[str, float]
    warnings: list[str]
    artifact_urls: dict[str, str]
