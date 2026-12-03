"""Benchmark the frozen baseline at each Phase 3 validation resolution."""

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
    protocol = json.loads((ROOT / "configs/experiments/model_selection_rubric.yaml").read_text())
    if protocol["selection_split"] != "val":
        parser.error("Resolution benchmarking requires the validation split")
    target = ROOT / "reports/benchmarking/resolution_results.csv"
    if target.exists():
        parser.error(f"Results already exist: {target}")

    import torch
    from ultralytics import YOLO

    baseline = load_config()
    rows = []
    for size in protocol["resolutions"]:
        torch.cuda.reset_peak_memory_stats()
        fixed = audit(run, imgsz=size)
        model = YOLO(str(run / "fit/weights/best.pt"), task="detect")
        ap = model.val(
            data=str(run / "dataset/dataset.yaml"),
            split="val",
            device=0,
            imgsz=size,
            batch=1,
            workers=0,
            rect=False,
            conf=0.001,
            iou=baseline["nms_iou"],
            max_det=baseline["train"]["max_det"],
            plots=False,
            project=str(run.parent / "phase3_resolution"),
            name=str(size),
        ).box
        row = {
            "imgsz": size,
            "fixed_input_shape": f"1x3x{size}x{size}",
            "map50": float(ap.map50),
            "map50_95": float(ap.map),
            "mae": fixed["counting"]["mae"],
            "rmse": fixed["counting"]["rmse"],
            "bias": fixed["counting"]["bias"],
            "f1": fixed["fixed_point_detection"]["f1"],
            "small_object_recall": fixed["box_sizes"]["small"]["recall"],
            "pipeline_p95_ms": fixed["framework_pipeline_p95_ms"],
            "peak_allocated_bytes": torch.cuda.max_memory_allocated(),
            "peak_reserved_bytes": torch.cuda.max_memory_reserved(),
        }
        rows.append(row)
        print(row, flush=True)
        del model
        torch.cuda.empty_cache()
    with target.open("x", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
