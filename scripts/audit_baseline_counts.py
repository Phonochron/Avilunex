"""Audit the frozen Phase 2 checkpoint on the official validation split."""

import csv
import json
from argparse import ArgumentParser
from collections import Counter
from pathlib import Path

from avilunex.evaluation.counting import count_errors
from avilunex.training.config import ROOT, frozen_rows, load_config, sha256

CHECKPOINT_SHA = "73ede7bc2c4aca8aa333985737db81072524564637a038d6677826546cfc4359"


def summarize_saved_counts(path: Path) -> dict:
    """Recalculate counts from the saved per-image evidence."""
    with path.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    truth = {int(row["image_id"]): int(row["ground_truth"]) for row in rows}
    predictions = {int(row["image_id"]): int(row["predicted"]) for row in rows}
    if len(truth) != len(rows):
        raise ValueError("Duplicate image ID in baseline counts")
    metrics, errors = count_errors(truth, predictions)
    return {
        "metrics": metrics,
        "signed_error_histogram": dict(
            sorted(Counter(row["signed_error"] for row in errors).items())
        ),
        "absolute_error_histogram": dict(
            sorted(Counter(row["absolute_error"] for row in errors).items())
        ),
        "highest_errors": sorted(errors, key=lambda row: (-row["absolute_error"], row["image_id"]))[
            :10
        ],
    }


def main() -> None:
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    args = parser.parse_args()
    run = args.run.resolve()
    config = load_config()
    _, rows = frozen_rows(config)
    validation = [row for row in rows if row["split"] == "val"]
    checkpoint = run / "fit/weights/best.pt"
    if sha256(checkpoint) != CHECKPOINT_SHA:
        raise ValueError("Frozen Phase 2 checkpoint checksum mismatch")
    counts_path = run / "evaluation/per_image_counts.csv"
    with counts_path.open(encoding="utf-8", newline="") as stream:
        saved = {int(row["image_id"]): int(row["ground_truth"]) for row in csv.DictReader(stream)}
    if saved != {row["image_id"]: row["annotations"] for row in validation}:
        raise ValueError("Saved counts do not match the validation manifest")
    report = summarize_saved_counts(counts_path)
    report.update(
        split="val",
        audit_status="partial",
        checkpoint_sha256=CHECKPOINT_SHA,
        manifest_sha256=config["manifest_sha256"],
        confidence=config["confidence"],
        nms_iou=config["nms_iou"],
        max_det=config["train"]["max_det"],
        source_run=run.name,
        pending=["fixed-threshold matching", "confidence distribution", "subgroup error analysis"],
    )
    target = ROOT / "reports/benchmarking/baseline_count_audit.json"
    target.parent.mkdir(exist_ok=True)
    with target.open("x", encoding="utf-8") as stream:
        stream.write(json.dumps(report, indent=2) + "\n")
    print(target)


if __name__ == "__main__":
    main()
