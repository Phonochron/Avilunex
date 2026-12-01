import csv
import json
from pathlib import Path

from fastapi import APIRouter

from avilunex.api.dependencies import JobService
from avilunex.training.config import ROOT

router = APIRouter()


def read_report(path: Path):
    if not path.is_file():
        return None
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream)) if path.suffix == ".csv" else json.load(stream)


@router.get("/model")
def model(jobs: JobService) -> dict:
    return {"schema_version": "1.0", **jobs.analytics.detector.metadata}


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
        },
        "phase6": {
            "runtime": read_report(reports / "optimization/runtime_benchmark.csv"),
            "video_runtime": read_report(reports / "optimization/runtime_video_benchmark.csv"),
            "selection": read_report(reports / "optimization/runtime_selection.json"),
        },
        "limitations": [
            "Different AP protocols cannot be compared directly",
            "Counts cover visible detections; field accuracy is unevaluated",
        ],
    }
