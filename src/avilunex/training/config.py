"""Baseline configuration and frozen train/validation inputs."""

import hashlib
import json
import os
import random
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CONFIG = ROOT / "configs/experiments/baseline_yolo11n_640.yaml"


def sha256(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def load_config(path: Path = CONFIG) -> dict:
    config = json.loads(path.read_text(encoding="utf-8"))
    train = config["train"]
    for key in ("imgsz", "epochs", "batch", "patience", "max_det"):
        if type(train[key]) is not int or train[key] <= 0:
            raise ValueError(f"{key} must be a positive integer")
    if type(train["workers"]) is not int or train["workers"] < 0:
        raise ValueError("workers must be a nonnegative integer")
    if train["device"] != 0 or train["task"] != "detect" or not train["val"]:
        raise ValueError("The baseline requires CUDA device 0 and detection validation")
    for key in ("confidence", "nms_iou"):
        if not 0 < config[key] <= 1:
            raise ValueError(f"{key} must be in (0, 1]")
    return config


def dataset_root(value: str, root: Path = ROOT) -> Path:
    config = (root / value).resolve()
    if not config.is_relative_to(root.resolve()) or not config.is_file():
        raise ValueError("Dataset YAML must exist inside the repository")
    return config.parent


def frozen_rows(config: dict) -> tuple[Path, list[dict]]:
    root = dataset_root(config["dataset"])
    manifest = root / "manifest.json"
    if sha256(manifest) != config["manifest_sha256"]:
        raise ValueError("Dataset manifest differs from the frozen Phase 1 version")
    rows = [
        row
        for row in json.loads(manifest.read_text(encoding="utf-8"))["images"]
        if row["split"] in {"train", "val"}
    ]
    if config["train"]["max_det"] <= max(row["annotations"] for row in rows):
        raise ValueError("max_det leaves no headroom over the train/validation maximum")
    return root, rows


def training_view(config: dict, target: Path, smoke: bool) -> tuple[Path, list[dict]]:
    import yaml

    root, rows = frozen_rows(config)
    if smoke:
        rng = random.Random(config["train"]["seed"])
        train = rng.sample([row for row in rows if row["split"] == "train"], 32)
        val = [row for row in rows if row["split"] == "val"]
        duplicate = next(row for row in val if row["image_id"] == 5737)
        rows = train + [duplicate] + rng.sample([row for row in val if row != duplicate], 15)

    for row in rows:
        source_label = root / row["label"]
        labels = source_label.read_text(encoding="utf-8").splitlines()
        if len(labels) != row["annotations"]:
            raise ValueError(f"Unexpected label count for {row['image_id']}")
        image, label = target / row["image"], target / row["label"]
        image.parent.mkdir(parents=True, exist_ok=True)
        label.parent.mkdir(parents=True, exist_ok=True)
        source_image = root / row["image"]
        with source_image.open("rb") as stream:
            stream.seek(-2, os.SEEK_END)
            complete_jpeg = stream.read() == bytes.fromhex("ffd9")
        if complete_jpeg:
            os.link(source_image, image)
        else:
            shutil.copyfile(source_image, image)
        shutil.copyfile(source_label, label)
    source = yaml.safe_load((root / "dataset.yaml").read_text(encoding="utf-8"))
    data = target / "dataset.yaml"
    data.write_text(
        yaml.safe_dump(
            {
                "path": str(target),
                "train": "images/train",
                "val": "images/val",
                "names": source["names"],
            }
        ),
        encoding="utf-8",
    )
    return data, rows
