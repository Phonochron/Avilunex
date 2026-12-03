"""Adapt a bounded API job to the existing video engine."""

import os
import shutil
import subprocess
from dataclasses import replace
from pathlib import Path

from avilunex.analytics.engine import Engine
from avilunex.api.errors import ApiError
from avilunex.api.settings import Settings
from avilunex.repository import ROOT
from avilunex.video.decoder import Decoder
from avilunex.video.engine import VideoEngine
from avilunex.video.schemas import VideoSettings


def validate_video(path: Path, settings: Settings) -> None:
    import cv2

    with path.open("rb") as file:
        if file.read(8)[4:8] != b"ftyp":
            raise ApiError(415, "Only MP4 container uploads are supported. Export a readable MP4.")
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
        raise ApiError(
            422, "Video cannot be decoded. Export a readable MP4, for example H.264."
        ) from error


def video_engine(analytics: Engine, fps: float) -> VideoEngine:
    defaults = VideoSettings.load(ROOT / "configs/video/default.yaml")
    return VideoEngine(analytics, replace(defaults, analysis_fps=fps))


def playback_encoder() -> str | None:
    return shutil.which(os.getenv("AVILUNEX_FFMPEG", "ffmpeg"))


def browser_playback(folder: Path, frames: int, fps: float, timeout: float) -> bool:
    """Produce a verified VP9 companion from the completed sampled MP4."""
    encoder = playback_encoder()
    if not encoder or timeout <= 0:
        return False
    output = folder / "playback.webm"
    success = False
    try:
        subprocess.run(
            [
                encoder,
                "-nostdin",
                "-v",
                "error",
                "-xerror",
                "-protocol_whitelist",
                "file",
                "-f",
                "mov",
                "-i",
                str(folder / "annotated.mp4"),
                "-map",
                "0:v:0",
                "-map_metadata",
                "-1",
                "-map_chapters",
                "-1",
                "-an",
                "-c:v",
                "libvpx-vp9",
                "-b:v",
                "0",
                "-crf",
                "32",
                "-cpu-used",
                "5",
                "-threads",
                "2",
                "-pix_fmt",
                "yuv420p",
                "-n",
                str(output),
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=timeout,
            check=True,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        with Decoder(output) as decoder:
            success = (
                abs(decoder.fps - fps) <= 0.02
                and sum(1 for _ in decoder) == frames
                and decoder.status == "EOF"
            )
        return success
    except (OSError, ValueError, subprocess.SubprocessError):
        return False
    finally:
        if not success:
            output.unlink(missing_ok=True)
