"""Stream structured rows and a constant-rate sampled MP4."""

import csv
import json
from pathlib import Path
from time import perf_counter
from typing import Self

import numpy as np
from PIL import Image, ImageDraw

from avilunex.video.decoder import Decoder

FIELDS = (
    "frame_index",
    "timestamp_seconds",
    "visible_count",
    "rolling_count",
    "concentration_index",
    "peak_zone_count",
    "peak_zone_share",
    "occupied_zone_ratio",
    "distribution_change",
    "inference_ms",
    "analysis_ms",
    "possible_truncation",
    "status",
)


class Rows:
    def __init__(self, folder: Path) -> None:
        self.folder = folder

    def __enter__(self) -> Self:
        self.jsonl = (self.folder / "frame_analytics.jsonl").open("x", encoding="utf-8")
        try:
            self.stream = (self.folder / "timeseries.csv").open("x", newline="", encoding="utf-8")
        except BaseException:
            self.jsonl.close()
            raise
        self.csv = csv.DictWriter(self.stream, FIELDS, extrasaction="ignore")
        self.csv.writeheader()
        return self

    def __exit__(self, *_: object) -> None:
        self.jsonl.close()
        self.stream.close()

    def write(self, row: dict) -> None:
        self.jsonl.write(json.dumps(row, allow_nan=False) + "\n")
        self.csv.writerow(row)
        self.jsonl.flush()
        self.stream.flush()


class VideoWriter:
    def __init__(self, path: Path, fps: float) -> None:
        self.path = path
        self.fps = fps
        self.frames = 0
        self.size = None
        self.writer = None
        self.seconds = 0.0

    def write(self, image: Image.Image, timestamp: float, count: int) -> None:
        import cv2

        started = perf_counter()
        size = image.size
        if self.writer is None:
            if self.path.exists():
                raise FileExistsError("Export path already exists")
            if any(dimension % 2 for dimension in size):
                raise ValueError("MP4 export requires even decoded dimensions")
            self.size = size
            self.writer = cv2.VideoWriter(
                str(self.path), cv2.VideoWriter_fourcc(*"mp4v"), self.fps, size
            )
            if not self.writer.isOpened():
                raise RuntimeError("Could not initialize the OpenCV mp4v writer")
        if size != self.size:
            raise ValueError("Export frame dimensions changed")
        ImageDraw.Draw(image).text(
            (8, 8),
            f"{timestamp:.3f}s  |  Visible: {count}",
            fill="white",
            stroke_width=2,
            stroke_fill="black",
        )
        self.writer.write(np.ascontiguousarray(np.asarray(image)[:, :, ::-1]))
        self.frames += 1
        self.seconds += perf_counter() - started

    def close(self) -> dict | None:
        if self.writer is None:
            return None
        self.writer.release()
        self.writer = None
        if not self.frames:
            raise RuntimeError("No frames were written to the video")
        with Decoder(self.path) as decoder:
            for _ in decoder:
                pass
            meta = decoder.metadata()
        if (
            meta["decoded_frames"] != self.frames
            or (meta["width"], meta["height"]) != self.size
            or meta["decoder_status"] != "EOF"
            or abs(meta["timing_fps"] - self.fps) > 0.02
        ):
            raise RuntimeError("Reopened export does not match written frames, size or FPS")
        return {
            **meta,
            "written_frames": self.frames,
            "requested_fps": self.fps,
            "duration_seconds": self.frames / meta["timing_fps"],
            "audio": "omitted",
            "timeline": "Uniform sampled playback; original timestamps in rows",
        }
