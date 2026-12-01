"""Incremental OpenCV video decoding and timestamp provenance."""

from collections.abc import Iterator
from dataclasses import dataclass
from math import isfinite
from pathlib import Path
from time import perf_counter
from typing import Self

import numpy as np


@dataclass(frozen=True)
class Frame:
    index: int
    timestamp: float
    provenance: str
    bgr: np.ndarray


class Decoder:
    def __init__(self, path: Path, fallback_fps: float | None = None) -> None:
        self.path = path
        self.fallback_fps = fallback_fps
        self.decoded = 0
        self.estimated = 0
        self.decode_seconds = 0.0
        self.last_timestamp = None
        self.status = "OPEN"

    def __enter__(self) -> Self:
        import cv2

        if not self.path.is_file():
            raise FileNotFoundError("Input video does not exist")
        self.capture = cv2.VideoCapture(str(self.path))
        try:
            if not self.capture.isOpened():
                raise ValueError("Cannot open video; input or codec may be unsupported")
            fps = self.capture.get(cv2.CAP_PROP_FPS)
            self.reported_fps = fps if isfinite(fps) and 0 < fps <= 1000 else None
            self.fps = self.reported_fps or self.fallback_fps
            if self.fps is None or not isfinite(self.fps) or not 0 < self.fps <= 1000:
                raise ValueError("Invalid source FPS metadata; supply --fallback-fps")
            reported = self.capture.get(cv2.CAP_PROP_FRAME_COUNT)
            self.reported_frames = int(reported) if isfinite(reported) and reported >= 1 else None
            self.codec = fourcc(self.capture.get(cv2.CAP_PROP_FOURCC))
            self.backend = self.capture.getBackendName()
            self.shape = None
        except BaseException:
            self.capture.release()
            raise
        return self

    def __exit__(self, *_: object) -> None:
        self.capture.release()

    def __iter__(self) -> Iterator[Frame]:
        import cv2

        while True:
            started = perf_counter()
            success, image = self.capture.read()
            self.decode_seconds += perf_counter() - started
            if not success:
                premature = self.reported_frames is not None and self.decoded < self.reported_frames
                self.status = "EMPTY" if not self.decoded else "SHORT_READ" if premature else "EOF"
                break
            if image is None or image.ndim != 3 or image.shape[2] != 3:
                raise ValueError("Decoder returned an invalid BGR frame")
            if not 0 < image.shape[0] * image.shape[1] <= 24_000_000:
                raise ValueError("Decoded frame exceeds supported image dimensions")
            if self.shape is None:
                self.shape = image.shape[:2]
            if image.shape[:2] != self.shape:
                raise ValueError("Video changes decoded dimensions midstream")
            timestamp = self.capture.get(cv2.CAP_PROP_POS_MSEC) / 1000
            provenance = "decoder"
            if (
                not isfinite(timestamp)
                or timestamp < 0
                or (self.last_timestamp is not None and timestamp <= self.last_timestamp)
            ):
                timestamp = (
                    self.last_timestamp + 1 / self.fps if self.last_timestamp is not None else 0.0
                )
                provenance = "estimated_from_fps"
                self.estimated += 1
            self.last_timestamp = timestamp
            index = self.decoded
            self.decoded += 1
            yield Frame(index, timestamp, provenance, image)

    def metadata(self) -> dict:
        height, width = self.shape or (None, None)
        return {
            "width": width,
            "height": height,
            "source_fps": self.reported_fps,
            "timing_fps": self.fps,
            "reported_frames": self.reported_frames,
            "decoded_frames": self.decoded,
            "estimated_timestamps": self.estimated,
            "codec": self.codec,
            "backend": self.backend,
            "decoder_status": self.status,
            "reported_duration_seconds": (
                self.reported_frames / self.reported_fps
                if self.reported_frames and self.reported_fps
                else None
            ),
        }


def fourcc(value: float) -> str | None:
    if not isfinite(value) or value <= 0:
        return None
    code = "".join(chr((int(value) >> offset) & 255) for offset in (0, 8, 16, 24))
    return code if code.isprintable() else None
