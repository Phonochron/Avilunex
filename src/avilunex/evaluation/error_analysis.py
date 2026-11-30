"""Measure fixed-point detection errors for the frozen validation baseline."""

from collections import Counter
from collections.abc import Callable
from pathlib import Path

from avilunex.evaluation.baseline import match_boxes
from avilunex.evaluation.counting import count_errors
from avilunex.training.baseline import local_runtime
from avilunex.training.config import frozen_rows, load_config, sha256

CHECKPOINT_SHA = "73ede7bc2c4aca8aa333985737db81072524564637a038d6677826546cfc4359"


def label_boxes(path: Path, height: int, width: int) -> list[tuple]:
    boxes = []
    for line in path.read_text(encoding="utf-8").splitlines():
        _, x, y, w, h = map(float, line.split())
        boxes.append(
            ((x - w / 2) * width, (y - h / 2) * height, (x + w / 2) * width, (y + h / 2) * height)
        )
    return boxes


def audit(
    run: Path,
    confidence: float | None = None,
    nms_iou: float | None = None,
    *,
    imgsz: int | None = None,
    checkpoint_sha: str = CHECKPOINT_SHA,
    transform: Callable | None = None,
) -> dict:
    config = load_config()
    _, manifest = frozen_rows(config)
    config["confidence"] = config["confidence"] if confidence is None else confidence
    config["nms_iou"] = config["nms_iou"] if nms_iou is None else nms_iou
    return _measure(
        run / "fit/weights/best.pt",
        checkpoint_sha,
        run / "dataset",
        manifest,
        "val",
        config,
        imgsz,
        transform,
    )


def _measure(
    checkpoint: Path,
    checkpoint_sha: str,
    dataset: Path,
    manifest: list[dict],
    split: str,
    config: dict,
    imgsz: int | None,
    transform: Callable | None = None,
) -> dict:
    local_runtime()
    import numpy as np
    import torch
    import ultralytics

    if any(not 0 < config[key] <= 1 for key in ("confidence", "nms_iou")):
        raise ValueError("Confidence and NMS IoU must be in (0, 1]")
    rows = {Path(row["image"]).name: row for row in manifest if row["split"] == split}
    if sha256(checkpoint) != checkpoint_sha:
        raise ValueError("Checkpoint checksum mismatch")
    if not torch.cuda.is_available():
        raise RuntimeError("CUDA unavailable")
    model = ultralytics.YOLO(str(checkpoint), task="detect")
    val_dir = (dataset / "images" / split).resolve()
    if {path.name for path in val_dir.iterdir() if path.is_file()} != rows.keys():
        raise ValueError("Evaluation images differ from the frozen manifest")
    options = {
        "batch": 1,
        "device": 0,
        "rect": False,
        "verbose": False,
        "imgsz": config["train"]["imgsz"] if imgsz is None else imgsz,
        "max_det": config["train"]["max_det"],
        "conf": config["confidence"],
        "iou": config["nms_iou"],
    }
    if transform is None:
        results = (
            (Path(result.path), result)
            for result in model.predict(str(val_dir), stream=True, **options)
        )
    else:
        results = (
            (path, model.predict(transform(path), **options)[0])
            for path in sorted(val_dir / name for name in rows)
        )
    counts = {}
    framework_truth = {}
    truths = {row["image_id"]: row["annotations"] for row in rows.values()}
    scores = []
    latency = []
    sizes = {key: Counter() for key in ("small", "medium", "large")}
    density = {key: {} for key in ("low", "medium", "high")}
    density_cutoffs = np.quantile(
        [r["annotations"] for r in manifest if r["split"] == "train"], [1 / 3, 2 / 3]
    )
    totals = Counter()
    for path, result in results:
        row = rows[path.name]
        if path.resolve().parent != val_dir:
            raise ValueError("Prediction source is outside the evaluation split")
        key = row["image_id"]
        if key in counts:
            raise ValueError("Duplicate prediction result")
        height, width = result.orig_shape
        labels = label_boxes(dataset / row["label"], height, width)
        if len(labels) != truths[key]:
            raise ValueError(f"Unexpected original label count: {key}")
        framework_truth[key] = len(set(labels))
        boxes = result.boxes.xyxy.cpu().tolist()
        counts[key] = len(boxes)
        scores.extend(result.boxes.conf.cpu().tolist())
        latency.append(sum(result.speed.values()))
        matched_labels, matched_boxes = match_boxes(labels, boxes)
        totals.update(
            tp=len(matched_boxes),
            fp=len(boxes) - len(matched_boxes),
            fn=len(labels) - len(matched_labels),
        )
        unmatched = [box for index, box in enumerate(boxes) if index not in matched_boxes]
        duplicate_candidates = [boxes[index] for index in sorted(matched_boxes)]
        _, duplicates = match_boxes(duplicate_candidates, unmatched)
        totals["possible_duplicate_fp"] += len(duplicates)
        for index, (x1, y1, x2, y2) in enumerate(labels):
            relative_area = (x2 - x1) * (y2 - y1) / (width * height)
            group = (
                "small" if relative_area < 0.01 else "large" if relative_area >= 0.05 else "medium"
            )
            sizes[group]["objects"] += 1
            sizes[group]["matched"] += index in matched_labels
        group = ("low", "medium", "high")[
            int(np.searchsorted(density_cutoffs, len(labels), side="left"))
        ]
        density[group][key] = len(labels)
    metrics, errors = count_errors(truths, counts)
    precision = totals["tp"] / max(1, totals["tp"] + totals["fp"])
    recall = totals["tp"] / (totals["tp"] + totals["fn"])
    return {
        "split": split,
        "source_run": checkpoint.parents[2].name,
        "checkpoint_sha256": checkpoint_sha,
        "manifest_sha256": config["manifest_sha256"],
        "confidence": config["confidence"],
        "nms_iou": config["nms_iou"],
        "max_det": config["train"]["max_det"],
        "torch": torch.__version__,
        "ultralytics": ultralytics.__version__,
        "gpu": torch.cuda.get_device_name(),
        "counting": metrics,
        "framework_effective_counting": count_errors(framework_truth, counts)[0],
        "signed_error_histogram": dict(
            sorted(Counter(row["signed_error"] for row in errors).items())
        ),
        "absolute_error_histogram": dict(
            sorted(Counter(row["absolute_error"] for row in errors).items())
        ),
        "fixed_point_detection": dict(
            totals,
            precision=precision,
            recall=recall,
            f1=2 * precision * recall / (precision + recall) if precision + recall else 0.0,
        ),
        "framework_pipeline_p50_ms": float(np.median(latency[10:])),
        "framework_pipeline_p95_ms": float(np.percentile(latency[10:], 95)),
        "latency_definition": "Batch 1; framework preprocess, inference and postprocess; excludes IO and analysis; first ten images excluded.",
        "matching": "Greedy descending IoU, one-to-one at IoU >= 0.50; original labels",
        "duplicate_proxy": "One-to-one overlap at IoU >= 0.50 between unmatched and matched predictions; lower-bound proxy, not proof",
        "confidence_histogram": {
            "edges": np.linspace(0, 1, 11).tolist(),
            "counts": np.histogram(scores, bins=np.linspace(0, 1, 11))[0].tolist(),
        },
        "density_cutoffs_from_train": density_cutoffs.tolist(),
        "density": {
            name: count_errors(group, {key: counts[key] for key in group})[0]
            for name, group in density.items()
            if group
        },
        "relative_box_area_cutoffs": [0.01, 0.05],
        "box_sizes": {
            key: dict(
                group, recall=group["matched"] / group["objects"] if group["objects"] else None
            )
            for key, group in sizes.items()
        },
        "highest_errors": sorted(errors, key=lambda row: (-row["absolute_error"], row["image_id"]))[
            :10
        ],
        "per_image_counts": errors,
    }
