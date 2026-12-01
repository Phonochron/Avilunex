"""Measure a single isolated runtime profile on fixed images and NESTLER clips."""

import argparse
import csv
import json
from pathlib import Path
from random import Random
from time import perf_counter

import numpy as np
import psutil

from avilunex.analytics.engine import Engine, read_image
from avilunex.analytics.schemas import Settings
from avilunex.inference.backend import RUNTIME, create_detector
from avilunex.inference.detector import load_selected
from avilunex.training.config import ROOT, frozen_rows, load_config
from avilunex.video.engine import VideoEngine
from avilunex.video.schemas import VideoSettings


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("backend", choices=["pytorch", "onnx"])
    parser.add_argument("device", choices=["cpu", "cuda"])
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    config = json.loads(RUNTIME.read_text())
    _, checkpoint = load_selected()
    _, manifest = frozen_rows(load_config())
    sample = Random(42).sample([r for r in manifest if r["split"] == "val"], 24)
    paths = [checkpoint.parents[2] / "dataset" / r["image"] for r in sample]
    process = psutil.Process()
    initial_rss = process.memory_info().rss
    started = perf_counter()
    detector = create_detector(args.backend, args.device)
    load_seconds = perf_counter() - started
    engine = Engine(detector, Settings())
    first = read_image(paths[0])
    for _ in range(8):
        engine.analyze_frame(first)
    peak_rss = process.memory_info().rss
    stages = []
    measure_gpu = args.device == "cuda" and args.backend == "pytorch"
    if measure_gpu:
        import torch

        torch.cuda.reset_peak_memory_stats()
    for path in paths * 2:
        result, _, _ = engine.analyze(path)
        time = result["durations_ms"]
        time["analytics"] = time["total"] - time["decode"] - time["inference"]
        stages.append(time)
        peak_rss = max(peak_rss, process.memory_info().rss)
    row = {
        "backend": args.backend,
        "device": detector.metadata["device"],
        "provider": detector.metadata["provider"],
        "threads": config["cpu_threads"],
        "load_seconds": load_seconds,
        "images": len(stages),
        "warmups": 8,
        "image_ids": ",".join(str(v["image_id"]) for v in sample),
        "artifact_bytes": (checkpoint if args.backend == "pytorch" else ROOT / config["onnx"])
        .stat()
        .st_size,
        "rss_start_bytes": initial_rss,
        "rss_peak_sampled_bytes": peak_rss,
        "gpu_peak_allocated_bytes": torch.cuda.max_memory_allocated() if measure_gpu else None,
        "gpu_peak_reserved_bytes": torch.cuda.max_memory_reserved() if measure_gpu else None,
        "images_per_second": 1000 / np.mean([v["total"] for v in stages]),
    }
    for name in (
        "decode",
        "preprocessing",
        "model_only",
        "postprocessing",
        "inference",
        "analytics",
        "total",
    ):
        values = [v[name] for v in stages]
        row.update(
            {
                f"{name}_mean_ms": float(np.mean(values)),
                f"{name}_p50_ms": float(np.median(values)),
                f"{name}_p95_ms": float(np.percentile(values, 95)),
            }
        )
    with (args.output / "images.csv").open("x", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, list(row))
        writer.writeheader()
        writer.writerow(row)
    clips = ROOT / "artifacts/video/nestler_official_15063494/remux"
    for path in sorted(clips.glob("clip_*.mp4")):
        if measure_gpu:
            torch.cuda.reset_peak_memory_stats()
        peak_rss = process.memory_info().rss

        def sample_memory(*_):
            nonlocal peak_rss
            peak_rss = max(peak_rss, process.memory_info().rss)

        result = VideoEngine(engine, VideoSettings(overlay="boxes")).analyze(
            path, args.output / path.stem, export=True, progress=sample_memory
        )
        if (
            result["status"] != "OK"
            or result["export"]["decoded_frames"] != result["analyzed_frames"]
        ):
            raise RuntimeError(f"Failed NESTLER benchmark: {path.name}")
        details = {
            "rss_peak_sampled_bytes": max(peak_rss, process.memory_info().rss),
            "gpu_peak_allocated_bytes": torch.cuda.max_memory_allocated() if measure_gpu else None,
            "gpu_peak_reserved_bytes": torch.cuda.max_memory_reserved() if measure_gpu else None,
        }
        (args.output / f"{path.stem}.json").write_text(
            json.dumps(result | details, indent=2), encoding="utf-8"
        )
        print(path.name, result["performance"]["total_seconds"], flush=True)


if __name__ == "__main__":
    main()
