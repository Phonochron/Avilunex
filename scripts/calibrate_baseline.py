"""Run a bounded validation-only threshold sweep with direct Ultralytics inference."""

import csv
import json
from argparse import ArgumentParser
from pathlib import Path

from avilunex.evaluation.error_analysis import audit
from avilunex.training.config import ROOT, load_config


def main() -> None:
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    args = parser.parse_args()
    run = args.run.resolve()
    config = json.loads((ROOT / "configs/experiments/threshold_calibration.yaml").read_text())
    if config["split"] != "val":
        parser.error("Calibration is restricted to validation")
    baseline = load_config()
    base_conf, base_iou = baseline["confidence"], baseline["nms_iou"]
    pairs = [(c, base_iou) for c in config["confidence"]]
    pairs += [(base_conf, i) for i in config["nms_iou"]]
    target = ROOT / "reports/benchmarking/threshold_results.csv"
    selected = target.with_name("provisional_calibration.json")
    if selected.exists():
        parser.error("Provisional calibration already exists")
    rows = {}

    def evaluate(pair: tuple[float, float]) -> None:
        if pair in rows:
            return
        result = audit(run, *pair)
        counts, detection = result["counting"], result["fixed_point_detection"]
        metrics = {key: counts[key] for key in ("mae", "rmse", "bias", "exact_accuracy")}
        metrics.update({key: detection[key] for key in ("precision", "recall", "f1")})
        rows[pair] = {
            "confidence": pair[0],
            "nms_iou": pair[1],
            "max_det": result["max_det"],
            **metrics,
            "framework_mae": result["framework_effective_counting"]["mae"],
            "density_low_mae": result["density"]["low"]["mae"],
            "density_medium_mae": result["density"]["medium"]["mae"],
            "density_high_mae": result["density"]["high"]["mae"],
            "framework_pipeline_p50_ms": result["framework_pipeline_p50_ms"],
            "framework_pipeline_p95_ms": result["framework_pipeline_p95_ms"],
        }
        print(pair, metrics, flush=True)

    def rank(row: dict) -> tuple:
        return row["mae"], abs(row["bias"]), -row["f1"], row["confidence"], row["nms_iou"]

    def write_row(pair: tuple[float, float], stream) -> None:
        evaluate(pair)
        writer = csv.DictWriter(stream, fieldnames=list(rows[pair]))
        if stream.tell() == 0:
            writer.writeheader()
        writer.writerow(rows[pair])
        stream.flush()

    with target.open("x", newline="", encoding="utf-8") as stream:
        for pair in dict.fromkeys(pairs):
            write_row(pair, stream)
        reference = rows[base_conf, base_iou]

        def eligible(row: dict) -> bool:
            return (
                row["f1"] >= reference["f1"] - config["f1_drop_limit"]
                and row["recall"] >= reference["recall"] - config["recall_drop_limit"]
                and row["density_high_mae"]
                <= reference["density_high_mae"] + config["dense_mae_increase_limit"]
            )

        confidences = sorted(
            (r for (c, i), r in rows.items() if c != base_conf and i == base_iou and eligible(r)),
            key=rank,
        )[:2]
        ious = sorted(
            (r for (c, i), r in rows.items() if c == base_conf and i != base_iou and eligible(r)),
            key=rank,
        )[:2]
        combined = [(c["confidence"], i["nms_iou"]) for c in confidences for i in ious]
        for pair in combined[: config["combined_budget"]]:
            write_row(pair, stream)
    winner = min((row for row in rows.values() if eligible(row)), key=rank)
    with selected.open("x", encoding="utf-8") as stream:
        json.dump(
            {"split": "val", "baseline": reference, "provisional": winner, "rule": config},
            stream,
            indent=2,
        )


if __name__ == "__main__":
    main()
