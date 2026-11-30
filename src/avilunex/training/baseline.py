"""Run the YOLO11n baseline with a local, isolated experiment directory."""

import json
import math
import os
import time
from contextlib import chdir
from datetime import datetime
from importlib.metadata import version
from pathlib import Path
from uuid import uuid4

from avilunex.training.config import CONFIG, ROOT, load_config, sha256, training_view

RUNS = ROOT / "artifacts/experiments"


def save_json(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def local_runtime() -> None:
    RUNS.mkdir(parents=True, exist_ok=True)
    os.environ["YOLO_CONFIG_DIR"] = str(RUNS / "ultralytics")
    os.environ["YOLO_OFFLINE"] = "true"


def run_training(smoke: bool, resume: Path | None = None, *, config_path: Path = CONFIG) -> Path:
    local_runtime()
    import torch
    from ultralytics import YOLO, settings

    if not torch.cuda.is_available():
        raise RuntimeError("CUDA is required for baseline training")
    settings.update({"sync": False, "mlflow": False, "weights_dir": str(ROOT / "artifacts/models")})
    config = load_config(config_path)
    spec = json.loads((ROOT / config["model"]).read_text(encoding="utf-8"))
    weights = ROOT / "artifacts/models" / spec["weights"]
    if sha256(weights) != spec["sha256"]:
        raise ValueError("Initial checkpoint checksum mismatch")
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    suffix = "smoke" if smoke else "full"
    checkpoint = resume.resolve() if resume else None
    if checkpoint:
        if not checkpoint.is_file() or checkpoint.name != "last.pt":
            raise ValueError("Resume requires the original run's weights/last.pt")
        run = checkpoint.parents[2]
        recorded = json.loads((run / "experiment.json").read_text(encoding="utf-8"))
        if recorded["config"] != config or recorded["smoke"] != smoke:
            raise ValueError("Configuration differs from the interrupted run")
        data = run / "dataset/dataset.yaml"
    else:
        run = RUNS / f"{config['name']}_{suffix}_{stamp}_{uuid4().hex[:6]}"
        run.mkdir()
        data, rows = training_view(config, run / "dataset", smoke)
        save_json(
            run / "experiment.json",
            {
                "config": config,
                "smoke": smoke,
                "initial_source": spec["url"],
                "initial_sha256": sha256(weights),
                "gpu": torch.cuda.get_device_name(0),
                "dependencies": {
                    pkg: version(pkg) for pkg in ("torch", "torchvision", "ultralytics", "mlflow")
                },
                "images": {
                    split: sum(row["split"] == split for row in rows) for split in ("train", "val")
                },
            },
        )

    model = YOLO(str(checkpoint or weights), task="detect")
    started = time.perf_counter()
    torch.cuda.reset_peak_memory_stats()

    def record_epoch(trainer) -> None:
        if trainer.epoch + 1 in recorded_epochs:
            return
        recorded_epochs.add(trainer.epoch + 1)
        torch.cuda.synchronize()
        loss = trainer.tloss.detach().cpu().tolist()
        if not all(math.isfinite(value) for value in [*loss, *trainer.metrics.values()]):
            raise RuntimeError("Non-finite training loss or validation metric")
        optimizer = trainer.optimizer
        entry = {
            "epoch": trainer.epoch + 1,
            "seconds": trainer.epoch_time,
            "loss": loss,
            "optimizer": type(optimizer).__name__,
            "initial_lr": optimizer.param_groups[0].get("initial_lr"),
            "peak_allocated_bytes": torch.cuda.max_memory_allocated(),
        }
        with (run / "epochs.jsonl").open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(entry, allow_nan=False) + "\n")

    def record_loader(trainer) -> None:
        validation = trainer.test_loader.dataset
        counts = {Path(item["im_file"]).name: len(item["cls"]) for item in validation.labels}
        save_json(
            run / "loader.json",
            {
                "train_images": len(trainer.train_loader.dataset),
                "train_boxes": sum(
                    len(item["cls"]) for item in trainer.train_loader.dataset.labels
                ),
                "val_images": len(validation),
                "val_boxes": sum(counts.values()),
                "val_counts_by_file": counts,
            },
        )

    recorded_epochs = set()
    model.add_callback("on_fit_epoch_end", record_epoch)
    model.add_callback("on_train_start", record_loader)
    with chdir(weights.parent):
        if checkpoint:
            model.train(resume=True, device=0)
        else:
            args = config["train"] | ({"epochs": 1} if smoke else {})
            model.train(
                **args, data=str(data), project=str(run), name="fit", exist_ok=False, plots=True
            )

    fit = run / "fit"
    best, last = fit / "weights/best.pt", fit / "weights/last.pt"
    if not best.is_file() or not last.is_file():
        raise RuntimeError("Training did not produce both checkpoints")
    epochs = [json.loads(line) for line in (run / "epochs.jsonl").read_text().splitlines()]
    save_json(
        run / "training_summary.json",
        {
            "epochs": max(row["epoch"] for row in epochs),
            "invocation_seconds": time.perf_counter() - started,
            "epoch_seconds": sum({row["epoch"]: row["seconds"] for row in epochs}.values()),
            "peak_allocated_bytes": max(row["peak_allocated_bytes"] for row in epochs),
            "optimizer": epochs[0]["optimizer"],
            "initial_lr": epochs[0]["initial_lr"],
            "checkpoints": {p.name: sha256(p) for p in (best, last)},
            "best_size_bytes": best.stat().st_size,
        },
    )
    print(f"Run: {run.relative_to(ROOT)}", flush=True)
    return run
