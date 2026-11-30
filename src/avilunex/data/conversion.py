"""Write and verify a portable YOLO detection dataset."""

import json
import math
import os
from pathlib import Path
from tempfile import TemporaryDirectory


def to_yolo(box: tuple, width: int, height: int) -> tuple:
    x, y, w, h = box
    return (x + w / 2) / width, (y + h / 2) / height, w / width, h / height


def to_coco(box: tuple, width: int, height: int) -> tuple:
    x, y, w, h = box
    return (x - w / 2) * width, (y - h / 2) * height, w * width, h * height


def convert(raw: Path, output: Path, records: list, categories: dict, source: dict) -> dict:
    classes = {cid: idx for idx, cid in enumerate(sorted(categories))}
    counts = {split: {"images": 0, "annotations": 0} for split in ("train", "val", "test")}
    max_error = 0.0
    manifest = []
    with TemporaryDirectory(dir=output.parent) as temporary:
        staged = Path(temporary) / "dataset"
        for split in counts:
            for folder in ("images", "labels"):
                (staged / folder / split).mkdir(parents=True)
        for row in records:
            split, name = row["split"], row["file_name"]
            width, height = row["width"], row["height"]
            image = Path("images") / split / name
            label = Path("labels") / split / Path(name).with_suffix(".txt")
            os.link(raw / row["source"], staged / image)
            lines = []
            for cid, *box in row["boxes"]:
                normalized = to_yolo(tuple(box), width, height)
                lines.append(f"{classes[cid]} " + " ".join(format(v, ".17g") for v in normalized))
            label_path = staged / label
            label_path.write_text("".join(line + "\n" for line in lines), encoding="utf-8")
            saved = label_path.read_text(encoding="utf-8").splitlines()
            for line, (cid, *original) in zip(saved, row["boxes"], strict=True):
                index, *values = line.split()
                normalized = tuple(map(float, values))
                if (
                    int(index) != classes[cid]
                    or not all(math.isfinite(v) and 0 <= v <= 1 for v in normalized)
                    or min(normalized[2:]) <= 0
                ):
                    raise ValueError(f"Invalid serialized YOLO label: {label}")
                recovered = to_coco(normalized, width, height)
                max_error = max(max_error, *(abs(a - b) for a, b in zip(original, recovered)))
            counts[split]["images"] += 1
            counts[split]["annotations"] += len(saved)
            manifest.append(
                {
                    "split": split,
                    "image_id": row["id"],
                    "source": row["source"],
                    "image": image.as_posix(),
                    "label": label.as_posix(),
                    "sha256": row["sha256"],
                    "annotations": len(saved),
                }
            )
        if max_error > 1e-8:
            raise ValueError(f"Coordinate round-trip exceeded tolerance: {max_error}")
        yaml = "".join(f"{split}: images/{split}\n" for split in counts)
        names = [categories[cid] for cid in sorted(categories)]
        (staged / "dataset.yaml").write_text(
            yaml + f"names: {json.dumps(names)}\n", encoding="utf-8"
        )
        payload = {
            "source": source,
            "counts": counts,
            "method": "COCO xywh to normalized YOLO; image hardlinks",
            "images": manifest,
        }
        manifest_text = json.dumps(payload, indent=2) + "\n"
        (staged / "manifest.json").write_text(manifest_text, encoding="utf-8", newline="\n")
        if output.exists():
            existing = output / "manifest.json"
            if not existing.is_file() or existing.read_text(encoding="utf-8") != manifest_text:
                raise FileExistsError(
                    f"Existing output differs; use a new output directory: {output.name}"
                )
            for candidate in staged.rglob("*"):
                if not candidate.is_file():
                    continue
                current = output / candidate.relative_to(staged)
                matches = current.is_file() and (
                    os.path.samefile(candidate, current)
                    if candidate.relative_to(staged).parts[0] == "images"
                    else candidate.read_bytes() == current.read_bytes()
                )
                if not matches:
                    raise ValueError(f"Existing output differs: {candidate.relative_to(staged)}")
            if {p.relative_to(output) for p in output.rglob("*") if p.is_file()} != {
                p.relative_to(staged) for p in staged.rglob("*") if p.is_file()
            }:
                raise ValueError("Existing output has unexpected files")
        else:
            staged.rename(output)
    return {
        "status": "verified",
        "counts": counts,
        "max_round_trip_error_pixels": max_error,
        "excluded_annotations": 0,
        "modified_annotations": 0,
        "class_map": classes,
    }
