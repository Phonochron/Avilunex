"""Evaluate the selected checkpoint on the full validation split."""

import csv
import json
import random
import shutil
import time
from pathlib import Path
from statistics import fmean

from avilunex.evaluation.counting import count_errors
from avilunex.training.baseline import RUNS, local_runtime, save_json
from avilunex.training.config import ROOT, frozen_rows, load_config, sha256


def predict_counts(model, run: Path, rows: list[dict], config: dict) -> tuple[dict, dict, dict]:
    import torch

    options = {
        "conf": config["confidence"],
        "iou": config["nms_iou"],
        "max_det": config["train"]["max_det"],
        "imgsz": config["train"]["imgsz"],
        "device": 0,
        "verbose": False,
        "rect": False,
    }
    paths = [run / "dataset" / row["image"] for row in rows]
    for _ in range(10):
        model.predict(str(paths[0]), **options)
    torch.cuda.synchronize()
    predictions, boxes, seconds = {}, {}, []
    for row, path in zip(rows, paths, strict=True):
        started = time.perf_counter()
        (result,) = model.predict(str(path), **options)
        torch.cuda.synchronize()
        seconds.append(time.perf_counter() - started)
        predictions[row["image_id"]] = len(result.boxes)
        boxes[row["image_id"]] = result.boxes.xyxy.cpu().tolist()

    sample = torch.zeros((1, 3, options["imgsz"], options["imgsz"]), device="cuda")
    network = model.predictor.model
    with torch.inference_mode():
        for _ in range(10):
            network(sample)
        torch.cuda.synchronize()
        started = time.perf_counter()
        for _ in range(50):
            network(sample)
        torch.cuda.synchronize()
    latency = {
        "batch": 1,
        "imgsz": options["imgsz"],
        "warmups": 10,
        "pipeline_mean_ms": 1000 * fmean(seconds),
        "model_only_mean_ms": 1000 * (time.perf_counter() - started) / 50,
        "model_only_iterations": 50,
    }
    return predictions, boxes, latency


def match_boxes(truth: list, predictions: list, threshold: float = 0.5) -> tuple[set, set]:
    candidates = []
    for i, (x1, y1, x2, y2) in enumerate(truth):
        for j, (a1, b1, a2, b2) in enumerate(predictions):
            area = max(0, min(x2, a2) - max(x1, a1)) * max(0, min(y2, b2) - max(y1, b1))
            if area:
                union = (x2 - x1) * (y2 - y1) + (a2 - a1) * (b2 - b1) - area
                if area / union >= threshold:
                    candidates.append((area / union, i, j))
    matched_truth, matched_predictions = set(), set()
    for _, i, j in sorted(candidates, reverse=True):
        if i not in matched_truth and j not in matched_predictions:
            matched_truth.add(i)
            matched_predictions.add(j)
    return matched_truth, matched_predictions


def preview_images(run: Path, rows: list[dict], boxes: dict, counts: list[dict]) -> None:
    from PIL import Image, ImageDraw

    by_id = {row["image_id"]: row for row in rows}
    ids = sorted(by_id)
    sample = random.Random(42).sample(ids, 8)
    high_error = sorted(counts, key=lambda row: (-row["absolute_error"], row["image_id"]))[:8]
    crowded = sorted(rows, key=lambda row: (-row["annotations"], row["image_id"]))[:4]
    groups = {
        "sample": sample,
        "high_error": [row["image_id"] for row in high_error],
        "crowded": [row["image_id"] for row in crowded],
    }
    target = run / "evaluation/previews"
    target.mkdir(exist_ok=True)
    small_misses = []
    annotations = {}
    for row in rows:
        image_id = row["image_id"]
        with Image.open(run / "dataset" / row["image"]) as image:
            width, height = image.size
        labels = []
        for label in (run / "dataset" / row["label"]).read_text().splitlines():
            _, x, y, w, h = map(float, label.split())
            labels.append(
                (
                    (x - w / 2) * width,
                    (y - h / 2) * height,
                    (x + w / 2) * width,
                    (y + h / 2) * height,
                )
            )
        matched_truth, matched_predictions = match_boxes(labels, boxes[image_id])
        annotations[image_id] = labels, matched_truth, matched_predictions
        missed = [
            (x2 - x1) * (y2 - y1)
            for i, (x1, y1, x2, y2) in enumerate(labels)
            if i not in matched_truth
        ]
        if missed:
            small_misses.append((min(missed), image_id))
    groups["small_miss"] = [image_id for _, image_id in sorted(small_misses)[:4]]

    for group, selected in groups.items():
        for image_id in selected:
            row = by_id[image_id]
            with Image.open(run / "dataset" / row["image"]) as opened:
                image = opened.convert("RGB")
            width, height = image.size
            truth = image.copy()
            labels, matched_truth, matched_predictions = annotations[image_id]
            draw = ImageDraw.Draw(truth)
            for i, box in enumerate(labels):
                draw.rectangle(box, outline="lime" if i in matched_truth else "magenta", width=3)
            draw = ImageDraw.Draw(image)
            for i, box in enumerate(boxes[image_id]):
                draw.rectangle(
                    box, outline="lime" if i in matched_predictions else "orange", width=3
                )
            panel = Image.new("RGB", (width * 2, height + 24))
            panel.paste(truth, (0, 24))
            panel.paste(image, (width, 24))
            draw = ImageDraw.Draw(panel)
            draw.text((5, 4), f"{image_id} | GT: {row['annotations']}", fill="white")
            draw.text((width + 5, 4), f"Predictions: {len(boxes[image_id])}", fill="white")
            panel.thumbnail((1500, 850))
            panel.save(target / f"{group}_{image_id}.jpg")


def evaluate(run: Path) -> None:
    local_runtime()
    import torch
    from ultralytics import YOLO

    run = run.resolve()
    config = load_config()
    record = json.loads((run / "experiment.json").read_text())
    if record["smoke"] or record["config"] != config:
        raise ValueError("Evaluation requires a completed run of the full baseline")
    if not torch.cuda.is_available():
        raise RuntimeError("CUDA is required for baseline evaluation")
    summary = json.loads((run / "training_summary.json").read_text())
    checkpoint = run / "fit/weights/best.pt"
    if sha256(checkpoint) != summary["checkpoints"]["best.pt"]:
        raise ValueError("Selected checkpoint checksum mismatch")
    _, frozen = frozen_rows(config)
    rows = [row for row in frozen if row["split"] == "val"]
    target = run / "evaluation"
    model = YOLO(str(checkpoint), task="detect")
    fit = config["train"]
    result = model.val(
        data=str(run / "dataset/dataset.yaml"),
        split="val",
        device=0,
        imgsz=fit["imgsz"],
        batch=fit["batch"],
        workers=fit["workers"],
        max_det=fit["max_det"],
        conf=0.001,
        iou=config["nms_iou"],
        project=str(run),
        name=target.name,
        plots=True,
        exist_ok=True,
    )
    box = result.box
    detection = {
        "map50": float(box.map50),
        "map50_95": float(box.map),
        "precision": float(box.mp),
        "recall": float(box.mr),
        "f1": float(box.f1.mean()),
        "confidence_floor": 0.001,
        "nms_iou": config["nms_iou"],
        "max_det": fit["max_det"],
    }
    predictions, boxes, latency = predict_counts(model, run, rows, config)
    if not any(predictions.values()):
        raise RuntimeError("Baseline produced no detections at the fixed confidence")
    original = {row["image_id"]: row["annotations"] for row in rows}
    loader = json.loads((run / "loader.json").read_text())["val_counts_by_file"]
    framework = {row["image_id"]: loader[Path(row["image"]).name] for row in rows}
    metrics, counts = count_errors(original, predictions)
    sensitivity, _ = count_errors(framework, predictions)
    metrics.update(
        {
            "confidence": config["confidence"],
            "nms_iou": config["nms_iou"],
            "max_det": fit["max_det"],
            "deduplicated_ground_truth": sensitivity,
            "ground_truth_difference": sum(original.values()) - sum(framework.values()),
        }
    )
    latency["parameters"] = sum(p.numel() for p in model.model.parameters())
    save_json(target / "detection_metrics.json", detection)
    save_json(target / "counting_metrics.json", metrics)
    save_json(target / "compute_metrics.json", latency | summary)
    with (target / "per_image_counts.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(counts[0]))
        writer.writeheader()
        writer.writerows(counts)
    preview_images(run, rows, boxes, counts)
    reports = ROOT / "reports/baseline"
    reports.mkdir(exist_ok=True)
    shutil.copyfile(run / "fit/results.csv", target / "training_metrics.csv")
    for name in (
        "training_metrics.csv",
        "detection_metrics.json",
        "counting_metrics.json",
        "per_image_counts.csv",
    ):
        shutil.copyfile(target / name, reports / name)
    track(run, record, summary, detection, metrics, latency)


def track(
    run: Path, record: dict, summary: dict, detection: dict, counts: dict, latency: dict
) -> None:
    try:
        import mlflow

        mlflow.set_tracking_uri(f"sqlite:///{(RUNS / 'mlflow.db').as_posix()}")
        mlflow.set_experiment("Avilunex-ChickenDet")
        with mlflow.start_run(run_name=record["config"]["name"]) as tracking_run:
            mlflow.log_params(record["config"]["train"])
            mlflow.log_param("actual_optimizer", summary["optimizer"])
            mlflow.log_dict(record, "experiment.json")
            mlflow.log_dict(summary, "checkpoints_and_training.json")
            mlflow.log_metrics({f"detect_{k}": v for k, v in detection.items()})
            mlflow.log_metrics(
                {f"count_{k}": v for k, v in counts.items() if isinstance(v, (int, float))}
            )
            mlflow.log_metrics(latency)
            for path in (run / "evaluation").glob("*.csv"):
                mlflow.log_artifact(str(path))
            for path in (run / "fit").glob("results.png"):
                mlflow.log_artifact(str(path))
            mlflow.set_tag("local_run", run.name)
            save_json(run / "mlflow_status.json", {"run_id": tracking_run.info.run_id})
    except Exception as error:  # noqa: BLE001 - Tracking is optional after reports are saved.
        save_json(run / "mlflow_status.json", {"error": str(error)})
        print("MLflow did not finish. Evaluation files remain available locally.")
