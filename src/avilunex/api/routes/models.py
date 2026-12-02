import csv
import json
from pathlib import Path

from fastapi import APIRouter

from avilunex import __version__
from avilunex.api.dependencies import JobService
from avilunex.api.services.video_service import playback_encoder
from avilunex.repository import ROOT

router = APIRouter()


def read_report(path: Path):
    if not path.is_file():
        return None
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream)) if path.suffix == ".csv" else json.load(stream)


@router.get("/model")
def model(jobs: JobService) -> dict:
    limits = jobs.settings.model_dump(
        include={
            "max_image_bytes",
            "max_video_bytes",
            "max_pixels",
            "max_video_seconds",
            "max_video_fps",
            "max_frames",
            "max_samples",
            "max_job_seconds",
            "queue_capacity",
        }
    )
    return {
        "schema_version": "1.0",
        "api_version": "1.0",
        "app_version": __version__,
        "limits": limits,
        "browser_playback": bool(playback_encoder()),
        **jobs.analytics.detector.metadata,
    }


@router.get("/benchmarks")
def benchmarks() -> dict:
    reports = ROOT / "reports"
    return {
        "schema_version": "1.0",
        "phase2": {
            "split": "val",
            "protocol": "Phase 2 standard validation and original operating-point counts",
            "detection": read_report(reports / "baseline/detection_metrics.json"),
            "counting": read_report(reports / "baseline/counting_metrics.json"),
        },
        "phase3": {
            "split": "val",
            "protocol": "Square batch-one AP; fixed-threshold F1 and original counts are separate",
            "comparison": read_report(reports / "benchmarking/model_comparison.csv"),
            "robustness": read_report(reports / "benchmarking/robustness_results.csv"),
            "efficiency": read_report(reports / "benchmarking/efficiency_results.csv"),
            "thresholds": read_report(reports / "benchmarking/threshold_results.csv"),
            "generalization": read_report(reports / "frontend/generalization.json"),
        },
        "phase6": {
            "runtime": read_report(reports / "optimization/runtime_benchmark.csv"),
            "video_runtime": read_report(reports / "optimization/runtime_video_benchmark.csv"),
            "selection": read_report(reports / "optimization/runtime_selection.json"),
            "parity": read_report(reports / "optimization/parity_results.json"),
        },
        "limitations": [
            "Different AP protocols cannot be compared directly",
            "Counts cover visible detections; field accuracy is unevaluated",
        ],
    }
