"""Rank complete validation results and freeze a model before held-out evaluation."""

import json
from datetime import UTC, datetime

from avilunex.evaluation.selection import eligible, score
from avilunex.training.config import ROOT, frozen_rows, load_config, sha256

FINALISTS = (
    "original_baseline",
    "calibrated_baseline",
    "higher_resolution_baseline",
    "yolo11s_validation",
)


def metrics(report: dict) -> dict:
    evaluations = report["evaluations"]
    clean = evaluations["clean"]
    counts = clean["counting"]
    return {
        "map50": report["map50"],
        "map50_95": report["map50_95"],
        "mae": counts["mae"],
        "absolute_bias": abs(counts["bias"]),
        "fixed_point_f1": clean["fixed_point_detection"]["f1"],
        "dense_mae": clean["density"]["high"]["mae"],
        "brightness_mae_increase": evaluations["brightness"]["counting"]["mae"] - counts["mae"],
        "blur_mae_increase": evaluations["blur"]["counting"]["mae"] - counts["mae"],
        "gpu_pipeline_p95_ms": report["efficiency"]["gpu_pipeline_p95_ms"],
        "cpu_pipeline_p95_ms": report["efficiency"]["cpu_pipeline_p95_ms"],
        "checkpoint_bytes": report["checkpoint_bytes"],
    }


def main() -> None:
    import numpy as np

    reports = ROOT / "reports/benchmarking"
    target = ROOT / "configs/experiments/selected_model.yaml"
    selection = reports / "selection_report.json"
    if target.exists() or selection.exists():
        raise FileExistsError("Selection is already recorded")
    rubric_path = target.with_name("model_selection_rubric.yaml")
    rubric = json.loads(rubric_path.read_text())
    data = {name: json.loads((reports / f"{name}.json").read_text()) for name in FINALISTS}
    config = load_config()
    frozen_rows(config)
    table = {}
    for name, report in data.items():
        clean = report["evaluations"]["clean"]
        if (
            report["split"] != "val"
            or clean["counting"]["images"] != 1067
            or clean["manifest_sha256"] != config["manifest_sha256"]
            or sha256(ROOT / report["checkpoint"]) != clean["checkpoint_sha256"]
        ):
            raise ValueError(f"Invalid validation evidence for {name}")
        raw = metrics(report)
        table[name] = {"metrics": raw, "scores": score(raw, rubric)}
    reference = table["original_baseline"]["metrics"]
    for row in table.values():
        row["eligible"] = eligible(row["metrics"], reference, rubric)
    best = max(row["scores"]["total"] for row in table.values() if row["eligible"])
    winner = min(
        (
            name
            for name, row in table.items()
            if row["eligible"] and best - row["scores"]["total"] <= 0.005
        ),
        key=lambda name: tuple(
            table[name]["metrics"][metric]
            for metric in ("mae", "gpu_pipeline_p95_ms", "checkpoint_bytes")
        ),
    )
    baseline, selected = data["original_baseline"], data[winner]
    validation_counts = [
        {
            row["image_id"]: row["absolute_error"]
            for row in item["evaluations"]["clean"]["per_image_counts"]
        }
        for item in (selected, baseline)
    ]
    candidate, original = validation_counts
    if candidate.keys() != original.keys():
        raise ValueError("Paired bootstrap requires identical validation IDs")
    errors = np.asarray([candidate[key] - original[key] for key in sorted(candidate)])
    boot = np.random.default_rng(42).choice(errors, (2000, len(errors))).mean(axis=1)

    def freeze(report: dict, architecture: str) -> dict:
        clean = report["evaluations"]["clean"]
        return {
            "architecture": architecture,
            "checkpoint": report["checkpoint"],
            "checkpoint_sha256": clean["checkpoint_sha256"],
            "imgsz": report["imgsz"],
            "confidence": clean["confidence"],
            "nms_iou": clean["nms_iou"],
            "max_det": clean["max_det"],
            "end_to_end": False,
        }

    frozen = {
        "selection": winner,
        "frozen_at_utc": datetime.now(UTC).isoformat(),
        "rubric_sha256": sha256(rubric_path),
        "dataset_manifest_sha256": config["manifest_sha256"],
        "class_names": {0: "Chicken"},
        "baseline": freeze(baseline, "YOLO11n"),
        "selected": freeze(selected, "YOLO11s" if winner == "yolo11s_validation" else "YOLO11n"),
        "test_protocol": {
            "split": "test",
            "images": 250,
            "ap_confidence_floor": 0.001,
            "ap_nms_iou": config["nms_iou"],
            "fixed_point_matching_iou": 0.5,
            "counting_ground_truth": "original annotations",
            "batch": 1,
        },
    }
    with selection.open("x", encoding="utf-8") as stream:
        json.dump(
            {
                "selection": winner,
                "split": "val",
                "finalists": table,
                "paired_mae_delta_95_ci": np.percentile(boot, [2.5, 97.5]).tolist(),
                "bootstrap_replicates": 2000,
                "freeze": frozen,
            },
            stream,
            indent=2,
        )
    with target.open("x", encoding="utf-8") as stream:
        json.dump(frozen, stream, indent=2)


if __name__ == "__main__":
    main()
