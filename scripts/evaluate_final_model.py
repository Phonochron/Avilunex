"""Evaluate the two frozen configurations once on the official held-out split."""

import json
import shutil
from tempfile import TemporaryDirectory

from avilunex.evaluation.error_analysis import CHECKPOINT_SHA, _measure
from avilunex.training.baseline import RUNS
from avilunex.training.config import ROOT, frozen_rows, load_config, sha256


def load_freeze(config: dict) -> tuple[dict, dict]:
    reports = ROOT / "reports/benchmarking"
    selection = json.loads((reports / "selection_report.json").read_text())
    path = ROOT / "configs/experiments/selected_model.yaml"
    frozen = json.loads(path.read_text())
    frozen.pop("inference_metadata", None)
    protocol = frozen["test_protocol"]
    if (
        frozen != selection["freeze"]
        or selection["split"] != "val"
        or selection["selection"] != frozen["selection"]
        or not selection["finalists"][frozen["selection"]]["eligible"]
        or frozen["rubric_sha256"] != sha256(path.with_name("model_selection_rubric.yaml"))
        or frozen["dataset_manifest_sha256"] != config["manifest_sha256"]
        or frozen["class_names"] != {"0": "Chicken"}
        or protocol
        != {
            "split": "test",
            "images": 250,
            "ap_confidence_floor": 0.001,
            "ap_nms_iou": config["nms_iou"],
            "fixed_point_matching_iou": 0.5,
            "counting_ground_truth": "original annotations",
            "batch": 1,
        }
    ):
        raise ValueError("Frozen selection is inconsistent with the validation record")
    for name in ("baseline", "selected"):
        model = frozen[name]
        checkpoint = (ROOT / model["checkpoint"]).resolve()
        if (
            not checkpoint.is_relative_to(RUNS.resolve())
            or sha256(checkpoint) != model["checkpoint_sha256"]
            or model["end_to_end"]
            or model["imgsz"] not in (640, 800, 960)
            or not all(0 < model[key] <= 1 for key in ("confidence", "nms_iou"))
            or model["max_det"] != config["train"]["max_det"]
        ):
            raise ValueError(f"Invalid frozen settings for {name}")
    base = frozen["baseline"]
    if (
        base["checkpoint_sha256"] != CHECKPOINT_SHA
        or base["imgsz"] != config["train"]["imgsz"]
        or base["confidence"] != config["confidence"]
        or base["nms_iou"] != config["nms_iou"]
    ):
        raise ValueError("Phase 2 baseline operating point changed")
    return frozen, selection


def main() -> None:
    from pathlib import Path

    import yaml
    from ultralytics import YOLO

    config = load_config()
    frozen, selection = load_freeze(config)
    reports = ROOT / "reports/benchmarking"
    target = reports / "final_test_metrics.json"
    if target.exists():
        raise FileExistsError(target)
    with (reports / "heldout_started.json").open("x", encoding="utf-8") as stream:
        json.dump(frozen, stream, indent=2)
    source, training_manifest = frozen_rows(config)
    test_rows = [
        row
        for row in json.loads((source / "manifest.json").read_text())["images"]
        if row["split"] == "test"
    ]
    if len(test_rows) != 250 or sum(row["annotations"] for row in test_rows) != 12620:
        raise ValueError("Held-out manifest does not match the official split")
    protocol = frozen["test_protocol"]
    results = {}
    with TemporaryDirectory(dir=RUNS) as folder:
        view = Path(folder)
        for row in test_rows:
            for key in ("image", "label"):
                target_file = view / row[key]
                target_file.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source / row[key], target_file)
        data = view / "dataset.yaml"
        data.write_text(
            yaml.safe_dump(
                {
                    "path": str(view),
                    "train": "images/test",
                    "val": "images/test",
                    "test": "images/test",
                    "names": ["Chicken"],
                }
            ),
            encoding="utf-8",
        )
        for name in ("baseline", "selected"):
            model = frozen[name]
            checkpoint = ROOT / model["checkpoint"]
            fixed = _measure(
                checkpoint,
                model["checkpoint_sha256"],
                view,
                training_manifest + test_rows,
                "test",
                config | {"confidence": model["confidence"], "nms_iou": model["nms_iou"]},
                model["imgsz"],
            )
            ap = (
                YOLO(str(checkpoint), task="detect")
                .val(
                    data=str(data),
                    split="test",
                    device=0,
                    imgsz=model["imgsz"],
                    batch=1,
                    workers=0,
                    rect=False,
                    conf=protocol["ap_confidence_floor"],
                    iou=protocol["ap_nms_iou"],
                    max_det=model["max_det"],
                    plots=False,
                    project=str(RUNS / "phase3_heldout"),
                    name=name,
                )
                .box
            )
            validation = selection["finalists"][
                "original_baseline" if name == "baseline" else frozen["selection"]
            ]["metrics"]
            headline = {
                "map50": float(ap.map50),
                "map50_95": float(ap.map),
                "mae": fixed["counting"]["mae"],
                "fixed_point_f1": fixed["fixed_point_detection"]["f1"],
            }
            results[name] = (
                fixed
                | headline
                | {
                    "test_minus_validation": {
                        key: value - validation[key] for key, value in headline.items()
                    }
                }
            )
    with target.open("x", encoding="utf-8") as stream:
        json.dump(
            {
                "freeze": frozen,
                "results": results,
                "provenance": "The publisher identifies F04 as held out. Local COCO metadata does not independently establish farm identity for every image.",
            },
            stream,
            indent=2,
        )


if __name__ == "__main__":
    main()
