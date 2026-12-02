"""Run repeatable CPU analytics against the same local fixtures in two environments."""

import argparse
import csv
import json
import sys
from hashlib import sha256
from importlib.metadata import distributions
from pathlib import Path
from time import perf_counter

from avilunex.analytics.engine import Engine, read_image
from avilunex.analytics.schemas import Settings
from avilunex.api.services.video_service import video_engine
from avilunex.inference.backend import create_detector
from avilunex.repository import ROOT
from avilunex.repository import sha256 as file_hash
from avilunex.video.decoder import Decoder

IMAGE_FIELDS = ("image", "detections", "counting", "grid", "density", "concentration")
VIDEO_FIELDS = (
    "source",
    "sampling",
    "decoded_frames",
    "analyzed_frames",
    "analyzed_video_duration_seconds",
    "visible_count",
    "concentration",
    "export",
    "stop_reason",
)
RESEARCH = {
    "torch",
    "torchvision",
    "ultralytics",
    "mlflow",
    "mlflow-skinny",
    "onnx",
    "onnxruntime-gpu",
    "matplotlib",
    "ipykernel",
    "nbformat",
    "opencv-python",
    "pytest",
    "ruff",
}


def video_rows(path: Path) -> list[dict]:
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        row.pop("inference_ms", None)
        row.pop("analysis_ms", None)
        rows.append(row)
    return rows


def csv_rows(path: Path) -> list[dict]:
    with path.open(encoding="utf-8", newline="") as stream:
        return [
            {k: v for k, v in row.items() if k not in {"inference_ms", "analysis_ms"}}
            for row in csv.DictReader(stream)
        ]


def run(model: Path | None, image: Path, video: Path, output: Path) -> dict:
    inventory = {item.metadata["Name"].lower(): item.version for item in distributions()}
    if model is not None and RESEARCH.intersection(inventory):
        raise ValueError(f"Non-production packages installed: {RESEARCH.intersection(inventory)}")
    started = perf_counter()
    detector = create_detector("onnx", "cpu", model)
    startup = perf_counter() - started
    engine = Engine(detector, Settings.load(ROOT / "configs/analytics/default.yaml"))
    pixels = read_image(image)
    result, density, visuals = engine.analyze_frame(pixels, visualize=True)
    output.mkdir(parents=True, exist_ok=False)
    for name, visual in visuals.items():
        visual.save(output / f"{name}.png")
    video_dir = output / "video"
    started = perf_counter()
    recording = video_engine(engine, 2).analyze(video, video_dir, export=True)
    elapsed = perf_counter() - started
    if recording["status"] != "OK" or not recording["export"]:
        raise ValueError(f"Real video failed: {recording['warnings']}")
    with Decoder(video_dir / "annotated.mp4") as decoder:
        frames = sum(1 for _ in decoder)
        if frames != recording["analyzed_frames"] or decoder.status != "EOF":
            raise ValueError("Video export did not decode to all sampled frames")
    loaded = RESEARCH.intersection(sys.modules)
    loaded.update(name for name in sys.modules if name.startswith("avilunex.training"))
    if model is not None and loaded:
        raise ValueError(f"Non-production packages loaded: {loaded}")
    comparison = {
        "image_sha256": file_hash(image),
        "video_sha256": file_hash(video),
        "image_pixel_sha256": sha256(pixels.tobytes()).hexdigest(),
        "image": {name: result[name] for name in IMAGE_FIELDS},
        "density_raster_sha256": sha256(density.tobytes()).hexdigest(),
        "image_artifacts": {name: file_hash(output / f"{name}.png") for name in visuals},
        "video": {name: recording.get(name) for name in VIDEO_FIELDS if name != "export"},
        "video_temporal": {
            name: recording[name] for name in ("counting", "distribution_change", "concentration")
        },
        "video_rows": video_rows(video_dir / "frame_analytics.jsonl"),
        "csv_rows": csv_rows(video_dir / "timeseries.csv"),
        "readable_export_frames": frames,
        "video_export": recording["export"],
    }
    return {
        "python": sys.version.split()[0],
        "provider": detector.metadata["provider"],
        "model_sha256": detector.metadata["onnx_sha256"],
        "inventory": inventory,
        "non_production_imports": sorted(loaded),
        "startup_seconds": startup,
        "image_ms": result["durations_ms"]["total"],
        "video_seconds": elapsed,
        "comparison": comparison,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("image", "video", "output"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    parser.add_argument("--model", type=Path)
    parser.add_argument("--reference", type=Path)
    args = parser.parse_args()
    evidence = run(args.model, args.image, args.video, args.output)
    if args.reference:
        reference = json.loads(args.reference.read_text(encoding="utf-8"))
        mismatches = [
            key
            for key, value in evidence["comparison"].items()
            if json.loads(json.dumps(value)) != reference["comparison"][key]
        ]
        evidence["parity_mismatches"] = mismatches
    result = args.output / "verification.json"
    result.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    print(result)
    if evidence.get("parity_mismatches"):
        parser.exit(1, f"Parity mismatches: {evidence['parity_mismatches']}\n")


if __name__ == "__main__":
    main()
