"""Evaluate validation finalists under clean and perturbed inputs."""

import argparse
import json
from functools import partial
from pathlib import Path
from random import Random
from time import perf_counter

from avilunex.evaluation.error_analysis import CHECKPOINT_SHA, audit
from avilunex.evaluation.robustness import perturb
from avilunex.training.config import ROOT, load_config, sha256


def efficiency(checkpoint: Path, images: list[Path], options: dict) -> dict:
    import numpy as np
    import torch
    from ultralytics import YOLO

    metrics = {}
    for device in ("cpu", "cuda:0"):
        gpu = device.startswith("cuda")
        model = YOLO(str(checkpoint), task="detect")
        if gpu:
            torch.cuda.reset_peak_memory_stats()
        options = options | {"device": device}
        for _ in range(10):
            model.predict(str(images[0]), **options)
        sample = torch.zeros((1, 3, options["imgsz"], options["imgsz"]), device=device)
        timings = {"pipeline": [], "model_only": []}
        with torch.inference_mode():
            for _ in range(10):
                model.predictor.model(sample)
            for path in images * 2:
                for name, invoke in (
                    ("pipeline", partial(model.predict, str(path), **options)),
                    ("model_only", partial(model.predictor.model, sample)),
                ):
                    if gpu:
                        torch.cuda.synchronize()
                    start = perf_counter()
                    invoke()
                    if gpu:
                        torch.cuda.synchronize()
                    timings[name].append((perf_counter() - start) * 1000)
        prefix = "gpu" if gpu else "cpu"
        for name, values in timings.items():
            metrics[f"{prefix}_{name}_p50_ms"] = float(np.median(values))
            metrics[f"{prefix}_{name}_p95_ms"] = float(np.percentile(values, 95))
            metrics[f"{prefix}_{name}_images_per_second"] = len(values) * 1000 / sum(values)
        if gpu:
            metrics["peak_allocated_bytes"] = torch.cuda.max_memory_allocated()
            metrics["peak_reserved_bytes"] = torch.cuda.max_memory_reserved()
        metrics["parameters"] = sum(p.numel() for p in model.model.parameters())
        del model, sample
        if gpu:
            torch.cuda.empty_cache()
    return metrics


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("name")
    parser.add_argument("--candidate", action="store_true")
    parser.add_argument("--imgsz", type=int, default=640, choices=(640, 800, 960))
    parser.add_argument("--confidence", type=float, required=True)
    parser.add_argument("--iou", type=float, required=True)
    args = parser.parse_args()
    if not args.name.isidentifier():
        parser.error("Name must be an identifier")
    run = args.run.resolve()
    target = ROOT / "reports/benchmarking" / f"{args.name}.json"
    if target.exists():
        parser.error(f"Results already exist: {target}")
    summary = json.loads((run / "training_summary.json").read_text())
    record = json.loads((run / "experiment.json").read_text())
    if record["smoke"]:
        parser.error("Only completed full training runs may be benchmarked")
    expected = summary["checkpoints"]["best.pt"] if args.candidate else CHECKPOINT_SHA
    checkpoint = run / "fit/weights/best.pt"
    if sha256(checkpoint) != expected:
        parser.error("Checkpoint checksum mismatch")

    import torch
    from ultralytics import YOLO

    torch.set_num_threads(4)
    fit = load_config()
    options = {
        "imgsz": args.imgsz,
        "max_det": fit["train"]["max_det"],
        "rect": False,
        "half": False,
        "conf": args.confidence,
        "iou": args.iou,
        "verbose": False,
    }
    evaluations = {
        kind: audit(
            run,
            args.confidence,
            args.iou,
            imgsz=args.imgsz,
            checkpoint_sha=expected,
            transform=None if kind == "clean" else partial(perturb, kind=kind),
        )
        for kind in ("clean", "brightness", "blur")
    }
    model = YOLO(str(checkpoint), task="detect")
    ap = model.val(
        data=str(run / "dataset/dataset.yaml"),
        split="val",
        device=0,
        batch=1,
        workers=0,
        plots=False,
        project=str(run.parent / "phase3_validation"),
        name=args.name,
        **(options | {"conf": 0.001, "iou": fit["nms_iou"]}),
    ).box
    del model
    images = Random(42).sample(sorted((run / "dataset/images/val").glob("*.jpg")), 32)
    timing = efficiency(checkpoint, images, options)
    report = {
        "split": "val",
        "checkpoint": str(checkpoint.relative_to(ROOT)),
        "imgsz": args.imgsz,
        "ap_nms_iou": fit["nms_iou"],
        "map50": float(ap.map50),
        "map50_95": float(ap.map),
        "checkpoint_bytes": checkpoint.stat().st_size,
        "training_seconds": summary["invocation_seconds"],
        "benchmark": {
            "images": [p.name for p in images],
            "repeats": 2,
            "warmups": 10,
            "cpu_threads": 4,
            "batch": 1,
            "precision": "FP32",
        },
        "efficiency": timing,
        "evaluations": evaluations,
    }
    with target.open("x", encoding="utf-8") as stream:
        json.dump(report, stream, indent=2)


if __name__ == "__main__":
    main()
