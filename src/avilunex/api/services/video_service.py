"""Adapt a bounded API job to the existing video engine."""

from dataclasses import replace
from pathlib import Path

from avilunex.analytics.engine import Engine
from avilunex.api.errors import ApiError
from avilunex.api.settings import Settings
from avilunex.training.config import ROOT
from avilunex.video.decoder import Decoder
from avilunex.video.engine import VideoEngine
from avilunex.video.schemas import VideoSettings


def validate_video(path: Path, settings: Settings) -> None:
    import cv2

    with path.open("rb") as file:
        if file.read(8)[4:8] != b"ftyp":
            raise ApiError(415, "Only MP4 container uploads are supported")
    try:
        with Decoder(path) as decoder:
            width = decoder.capture.get(cv2.CAP_PROP_FRAME_WIDTH)
            height = decoder.capture.get(cv2.CAP_PROP_FRAME_HEIGHT)
            if width * height > settings.max_pixels:
                raise ApiError(413, "Video frame exceeds decoded pixel limit")
            first = next(iter(decoder), None)
            if first is None:
                raise ApiError(422, "Video has no readable frames")
            if first.bgr.shape[0] * first.bgr.shape[1] > settings.max_pixels:
                raise ApiError(413, "Video frame exceeds decoded pixel limit")
    except (ValueError, OSError, cv2.error) as error:
        raise ApiError(422, "Video cannot be decoded") from error


def video_engine(analytics: Engine, fps: float) -> VideoEngine:
    defaults = VideoSettings.load(ROOT / "configs/video/default.yaml")
    return VideoEngine(analytics, replace(defaults, analysis_fps=fps))
