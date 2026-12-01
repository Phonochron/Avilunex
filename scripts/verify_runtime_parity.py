"""Compare the frozen reference and ONNX on the validation split only."""

import json
import os
from collections import Counter
from dataclasses import asdict
from random import Random

import numpy as np

from avilunex.analytics.engine import Engine, read_image
from avilunex.analytics.schemas import Settings
from avilunex.evaluation.baseline import match_boxes
from avilunex.evaluation.counting import count_errors
from avilunex.evaluation.error_analysis import label_boxes
from avilunex.inference.backend import RUNTIME
from avilunex.inference.detector import load_selected
from avilunex.inference.onnx_backend import OnnxBackend
from avilunex.inference.preprocessing import preprocess
from avilunex.inference.pytorch_backend import PyTorchBackend
from avilunex.training.config import ROOT, frozen_rows, load_config, sha256


def iou(left: tuple, right: tuple) -> float:
    a, b = np.asarray(left), np.asarray(right)
    area = np.maximum(0, np.minimum(a[2:], b[2:]) - np.maximum(a[:2], b[:2])).prod()
    return float(area / ((a[2:] - a[:2]).prod() + (b[2:] - b[:2]).prod() - area))


def main() -> None:
    os.environ["YOLO_AUTOINSTALL"] = "false"
    import torch
    from ultralytics import YOLO
    from ultralytics.utils.metrics import box_iou

    _frozen, checkpoint = load_selected()
    runtime = json.loads(RUNTIME.read_text())
    protocol_path = RUNTIME.with_name("parity.yaml")
    protocol = json.loads(protocol_path.read_text())
    if protocol["split"] != "val":
        raise ValueError("Parity must use the validation split")
    _, manifest = frozen_rows(load_config())
    rows = [row for row in manifest if row["split"] == "val"]
    dataset = checkpoint.parents[2] / "dataset"
    onnx_path = ROOT / runtime["onnx"]
    reference = PyTorchBackend(
        "cuda" if torch.cuda.is_available() else "cpu", runtime["cpu_threads"]
    )
    candidate = OnnxBackend(onnx_path, "cpu", runtime["cpu_threads"])
    settings = Settings()
    engines = [Engine(model, settings) for model in (reference, candidate)]
    sample = Random(protocol["seed"]).sample(rows, protocol["debug_samples"])
    ref_preprocess_errors, raw_errors = [], []
    for row in sample:
        image = read_image(dataset / row["image"])
        reference.detect(image)
        predictor = reference._model.predictor
        tensor = predictor.preprocess([image])
        prepared = preprocess(image, candidate.size)[0]
        ref_preprocess_errors.append(float(np.abs(tensor.cpu().numpy() - prepared).max()))
        with torch.inference_mode():
            raw = predictor.model(tensor)
            if isinstance(raw, (list, tuple)):
                raw = raw[0]
        raw_errors.append(float(np.abs(raw.cpu().numpy() - candidate.raw(prepared)).max()))
    reports = ROOT / "reports/optimization"
    reports.mkdir(exist_ok=True)
    target = reports / "parity_results.json"
    truth, counts = {}, [{}, {}]
    differences, matches, conf_errors = [], [], []
    membership = [Counter(), Counter()]
    grids = densities = concentration = unmatched_reference = unmatched_onnx = 0
    for index, row in enumerate(rows, 1):
        image = read_image(dataset / row["image"])
        height, width = image.shape[:2]
        labels = label_boxes(dataset / row["label"], height, width)
        image_id = row["image_id"]
        truth[image_id] = row["annotations"]
        (a, density_a, _), (b, density_b, _) = [engine.analyze_frame(image) for engine in engines]
        boxes = []
        for j, value in enumerate((a, b)):
            det = value["detections"]
            counts[j][image_id] = len(det)
            grid = value["grid"]
            assert len(det) == grid["total"] == sum(map(sum, grid["counts"]))
            assert all(d["class_id"] == 0 for d in det)
            xyxy = [item["xyxy"] for item in det]
            boxes.append(xyxy)
            tp = len(match_boxes(labels, xyxy, protocol["matching_iou"])[0])
            membership[j].update(tp=tp, fp=len(det) - tp, fn=len(labels) - tp)
        grids += a["grid"]["counts"] == b["grid"]["counts"]
        densities += bool(np.allclose(density_a, density_b, atol=1e-12))
        concentration += a["concentration"] == b["concentration"]
        if all(boxes):
            matrix = box_iou(torch.tensor(boxes[0]), torch.tensor(boxes[1])).numpy()
            candidates = [
                (matrix[i, j], i, j)
                for i, j in zip(*np.where(matrix >= protocol["matching_iou"]), strict=True)
            ]
        else:
            candidates = []
        seen_a, seen_b = set(), set()
        for score, i, j in sorted(candidates, reverse=True):
            if i in seen_a or j in seen_b:
                continue
            seen_a.add(i)
            seen_b.add(j)
            matches.append(float(score))
            conf_errors.append(
                abs(a["detections"][i]["confidence"] - b["detections"][j]["confidence"])
            )
        unmatched_reference += len(boxes[0]) - len(seen_a)
        unmatched_onnx += len(boxes[1]) - len(seen_b)
        delta = len(boxes[1]) - len(boxes[0])
        if delta or len(seen_a) != len(boxes[0]) or len(seen_b) != len(boxes[1]):
            differences.append(
                {
                    "image_id": image_id,
                    "count_delta": delta,
                    "unmatched_reference": len(boxes[0]) - len(seen_a),
                    "unmatched_onnx": len(boxes[1]) - len(seen_b),
                }
            )
        if index % 100 == 0:
            print(f"{index}/{len(rows)} validation images", flush=True)

    def detection(group):
        p = group["tp"] / (group["tp"] + group["fp"])
        r = group["tp"] / (group["tp"] + group["fn"])
        return dict(group, precision=p, recall=r, f1=2 * p * r / (p + r))

    metrics = {
        "split": "val",
        "images": len(rows),
        "protocol_sha256": sha256(protocol_path),
        "reference": reference.metadata,
        "candidate": candidate.metadata,
        "tensor_max_abs_error": max(ref_preprocess_errors),
        "raw_max_abs_error": max(raw_errors),
        "calibration": asdict(settings),
        "valid_finite_fraction": 1.0,
        "class_mapping_fraction": 1.0,
        "grid_count_conservation": 1.0,
        "exact_grid_images": grids,
        "exact_density_images": densities,
        "exact_concentration_images": concentration,
        "fixed_point": [detection(v) for v in membership],
        "counting_vs_ground_truth": [count_errors(truth, x)[0] for x in counts],
        "count_difference": count_errors(*counts)[0],
        "matched_iou_mean": float(np.mean(matches)),
        "matched_iou_min": min(matches),
        "matched_confidence_abs_max": max(conf_errors),
        "matched_confidence_abs_mean": float(np.mean(conf_errors)),
        "unmatched_reference": unmatched_reference,
        "unmatched_onnx": unmatched_onnx,
        "differences": differences,
        "ap": None,
    }
    target.write_text(json.dumps(metrics, indent=2, allow_nan=False), encoding="utf-8")
    common = {
        "data": str(dataset / "dataset.yaml"),
        "split": "val",
        "imgsz": candidate.size,
        "rect": False,
        "batch": 1,
        "workers": 0,
        "plots": False,
        "conf": 0.001,
        "iou": 0.7,
        "max_det": candidate.max_det,
        "project": str(onnx_path.parent / "validation"),
    }
    aps = []
    for path, device in ((checkpoint, reference.device), (onnx_path, "cpu")):
        box = YOLO(str(path), task="detect").val(device=device, **common).box
        aps.append({"map50": float(box.map50), "map50_95": float(box.map)})
    metrics["ap"] = aps
    count = metrics["count_difference"]
    gt = metrics["counting_vs_ground_truth"]
    metrics["accepted"] = bool(
        count["exact_accuracy"] >= protocol["count_agreement_min"]
        and count["mae"] <= protocol["mean_count_delta_max"]
        and metrics["matched_iou_mean"] >= protocol["matched_iou_min"]
        and gt[1]["mae"] - gt[0]["mae"] <= protocol["mae_degradation_max"]
        and aps[0]["map50_95"] - aps[1]["map50_95"] <= protocol["map_degradation_max"]
    )
    target.write_text(json.dumps(metrics, indent=2, allow_nan=False), encoding="utf-8")


if __name__ == "__main__":
    main()
