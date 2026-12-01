"""Local upload and artifact boundaries."""

import json
import re
import shutil
from pathlib import Path
from typing import BinaryIO

from avilunex.api.errors import ApiError

NAMES = {
    "analysis.json",
    "annotated.jpg",
    "grid_overlay.jpg",
    "density_overlay.jpg",
    "density_heatmap.jpg",
    "video_summary.json",
    "frame_analytics.jsonl",
    "timeseries.csv",
    "annotated.mp4",
    "playback.webm",
}


class ArtifactStore:
    def __init__(self, root: Path, quota: int) -> None:
        self.root = root.resolve()
        self.root.mkdir(parents=True, exist_ok=True)
        self.quota = quota

    def folder(self, job: str) -> Path:
        if not re.fullmatch(r"[0-9a-f]{32}", job):
            raise ApiError(404, "Job not found")
        path = self.root / job
        if path.is_symlink() or not path.resolve().is_relative_to(self.root):
            raise ApiError(404, "Job not found")
        return path

    def available(self) -> int:
        used = 0
        for pattern in ("*/output/*", "*/upload.*"):
            for path in self.root.glob(pattern):
                try:
                    if not path.is_symlink() and path.is_file():
                        used += path.stat().st_size
                except FileNotFoundError:
                    continue
        return min(self.quota - used, shutil.disk_usage(self.root).free)

    def upload(self, job: str, stream: BinaryIO, name: str, limit: int) -> Path:
        folder = self.folder(job)
        folder.mkdir()
        path = folder / name
        total = 0
        available = self.available()
        with path.open("xb") as file:
            while chunk := stream.read(1024 * 1024):
                total += len(chunk)
                if total > limit:
                    raise ApiError(413, "Upload too large")
                if total > available:
                    raise ApiError(507, "Local storage quota reached")
                file.write(chunk)
        if not total:
            raise ApiError(422, "Upload is empty")
        return path

    def artifact(self, job: str, name: str) -> Path:
        if name not in NAMES:
            raise ApiError(404, "Artifact not found")
        folder = self.folder(job)
        assets = folder / "output"
        path = assets / name
        if assets.is_symlink() or path.is_symlink() or not path.resolve().is_relative_to(folder):
            raise ApiError(404, "Artifact not found")
        if not path.is_file():
            raise ApiError(404, "Artifact not found")
        return path

    def delete(self, job: str) -> bool:
        folder = self.folder(job)
        shutil.rmtree(folder, ignore_errors=True)
        return not folder.exists()


def write_json(path: Path, result: dict) -> None:
    with path.open("x", encoding="utf-8") as file:
        json.dump(result, file, allow_nan=False)
