"""Run the still-image analytics pipeline with an injected detector."""

from dataclasses import asdict
from pathlib import Path
from time import perf_counter
from typing import Protocol

import numpy as np
from PIL import Image

from avilunex.analytics.counting import summarize
from avilunex.analytics.crowding import concentration
from avilunex.analytics.density import density
from avilunex.analytics.schemas import Detection, Settings
from avilunex.analytics.spatial import grid
from avilunex.analytics.visualization import overlays

LIMITATIONS = [
    "Counts represent visible detections. Detection errors propagate into spatial metrics.",
    "Density is relative to each image; it has no physical area units.",
    "Camera perspective, field of view, grid size and count affect concentration.",
    "Concentration is descriptive and does not assess animal welfare.",
]


class ImageDetector(Protocol):
    metadata: dict

    def detect(self, image: np.ndarray) -> tuple[list[Detection], dict[str, float]]: ...


def read_image(path: Path) -> np.ndarray:
    with Image.open(path) as image:
        if image.format not in {"JPEG", "PNG", "WEBP", "BMP", "TIFF"} or (
            getattr(image, "n_frames", 1) != 1
        ):
            raise ValueError("Expected a supported still image")
        if image.width * image.height > 24_000_000:
            raise ValueError("Image exceeds the 24 megapixel limit")
        return np.ascontiguousarray(np.asarray(image.convert("RGB"))[:, :, ::-1])


class Engine:
    def __init__(self, detector: ImageDetector, settings: Settings) -> None:
        self.detector = detector
        self.settings = settings

    def analyze(
        self, path: Path, visualize: bool = False
    ) -> tuple[dict, np.ndarray, dict[str, Image.Image]]:
        started = perf_counter()
        image = read_image(path)
        decoded = perf_counter()
        result, raw, visuals = self.analyze_frame(image, visualize)
        result["durations_ms"]["decode"] = 1000 * (decoded - started)
        result["durations_ms"]["total"] += result["durations_ms"]["decode"]
        return result, raw, visuals

    def analyze_frame(
        self, image: np.ndarray, visualize: bool = False
    ) -> tuple[dict, np.ndarray, dict[str, Image.Image]]:
        """Analyze a decoded uint8 BGR frame."""
        started = perf_counter()
        if image.ndim != 3 or image.shape[2] != 3 or image.dtype != np.uint8:
            raise ValueError("Expected a uint8 HWC BGR image")
        height, width = image.shape[:2]
        if not 0 < width * height <= 24_000_000:
            raise ValueError("Image must contain 1 to 24 million pixels")
        detections, durations = self.detector.detect(image)
        detections = [item for item in detections if item.class_id == 0]
        metadata = self.detector.metadata
        stage = perf_counter()
        count = summarize(detections, metadata["inference"]["max_det"], metadata["model_id"])
        counted = perf_counter()
        zones = grid(detections, width, height, self.settings.rows, self.settings.columns)
        sci = concentration(zones, self.settings.minimum_count)
        spatial_done = perf_counter()
        raw, normalized, density_meta = density(detections, width, height, self.settings)
        density_done = perf_counter()
        visuals = overlays(image, detections, zones, normalized, self.settings) if visualize else {}
        data = {
            "schema_version": "1.0",
            "status": "OK",
            **metadata,
            "image": {"width": width, "height": height},
            "detections": [asdict(item) for item in detections],
            "counting": count,
            "grid": zones,
            "density": density_meta,
            "concentration": sci,
            "limitations": LIMITATIONS.copy(),
            "warnings": ["Possible max_det truncation"] if count["possible_truncation"] else [],
            "artifacts": {},
        }
        data["durations_ms"] = {
            **durations,
            "decode": 0.0,
            "counting": 1000 * (counted - stage),
            "spatial": 1000 * (spatial_done - counted),
            "density": 1000 * (density_done - spatial_done),
            "visualization": 1000 * (perf_counter() - density_done) if visualize else 0.0,
            "total": 1000 * (perf_counter() - started),
        }
        return data, raw, visuals
