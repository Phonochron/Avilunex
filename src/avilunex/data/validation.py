"""Audit COCO detection records and exact image identity."""

import hashlib
import io
import json
import math
import zlib
from collections import defaultdict
from pathlib import Path

from PIL import Image


def box_valid(box: list, width: int, height: int) -> bool:
    if len(box) != 4 or not all(isinstance(v, (int, float)) and math.isfinite(v) for v in box):
        return False
    x, y, w, h = box
    return x >= 0 and y >= 0 and w > 0 and h > 0 and x + w <= width and y + h <= height


def duplicate_groups(records: list[dict], key: str) -> list[dict]:
    groups = defaultdict(list)
    for row in records:
        groups[row[key]].append(row)
    return [
        {
            "images": [f"{r['split']}/{r['file_name']}" for r in group],
            "cross_split": len({r["split"] for r in group}) > 1,
            "annotation_conflict": len({r["boxes"] for r in group}) > 1,
        }
        for group in groups.values()
        if len(group) > 1
    ]


def audit(raw: Path, config: dict, archive_crc: dict) -> tuple[list, dict, dict, dict]:
    errors, warnings, records = [], [], []
    categories, counts = {}, {}
    for split, (folder, expected_images, expected_boxes) in config["splits"].items():
        annotation_path = f"annotations/instances_{folder}.json"
        raw_json = (raw / annotation_path).read_bytes()
        if zlib.crc32(raw_json) != archive_crc[annotation_path]:
            raise ValueError(f"Raw annotation CRC mismatch: {annotation_path}")
        coco = json.loads(raw_json)
        split_categories = {c["id"]: c["name"] for c in coco["categories"]}
        if (
            not split_categories
            or len(split_categories) != len(coco["categories"])
            or len(set(split_categories.values())) != len(split_categories)
            or (categories and categories != split_categories)
        ):
            errors.append(f"{split}: invalid or inconsistent category IDs/names")
        categories = split_categories
        images = {i["id"]: i for i in coco["images"]}
        if len(images) != len(coco["images"]):
            errors.append(f"{split}: duplicate image IDs")
        seen_ids, seen_boxes = set(), {}
        annotations = defaultdict(list)
        for annotation in coco["annotations"]:
            aid, iid, cid = (annotation[k] for k in ("id", "image_id", "category_id"))
            if aid in seen_ids:
                errors.append(f"{split}: duplicate annotation ID {aid}")
            seen_ids.add(aid)
            image = images.get(iid)
            if image is None or cid not in categories:
                errors.append(f"{split}: orphan image/category reference in annotation {aid}")
                continue
            box = annotation["bbox"]
            if not box_valid(box, image["width"], image["height"]):
                errors.append(f"{split}: invalid bbox in annotation {aid}: {box}")
                continue
            signature = (iid, cid, *box)
            if signature in seen_boxes:
                warnings.append(
                    {
                        "type": "identical_detection_box",
                        "split": split,
                        "image_id": iid,
                        "annotation_ids": [seen_boxes[signature], aid],
                    }
                )
            seen_boxes[signature] = aid
            polygons = annotation.get("segmentation")
            if isinstance(polygons, list) and (
                not polygons or any(len(p) < 6 or len(p) % 2 for p in polygons)
            ):
                warnings.append({"type": "degenerate_polygon", "split": split, "id": aid})
            annotations[iid].append((cid, *box))

        expected_paths = set()
        stems = set()
        for iid, image in sorted(images.items()):
            name = image["file_name"]
            relative = f"images/{folder}/{name}"
            stem = Path(name).stem.casefold()
            if Path(name).name != name or "/" in name or "\\" in name or stem in stems:
                errors.append(f"{split}: unsafe filename or YOLO label collision: {name}")
                continue
            stems.add(stem)
            expected_paths.add(relative)
            try:
                data = (raw / relative).read_bytes()
                if zlib.crc32(data) != archive_crc.get(relative):
                    raise ValueError("archive CRC mismatch")
                with Image.open(io.BytesIO(data)) as decoded:
                    if decoded.size != (image["width"], image["height"]):
                        raise ValueError("COCO dimensions differ from decoded image")
                    pixels = decoded.convert("RGB").tobytes()
                pixel_hash = hashlib.sha256(f"{image['width']}x{image['height']}:".encode())
                pixel_hash.update(pixels)
            except (OSError, ValueError) as exc:
                errors.append(f"{relative}: {exc.strerror if isinstance(exc, OSError) else exc}")
                continue
            records.append(
                {
                    **image,
                    "split": split,
                    "source": relative,
                    "boxes": tuple(sorted(annotations.get(iid, ()))),
                    "sha256": hashlib.sha256(data).hexdigest(),
                    "rgb_sha256": pixel_hash.hexdigest(),
                }
            )

        observed = {
            f"images/{folder}/{p.name}" for p in (raw / "images" / folder).iterdir() if p.is_file()
        }
        errors.extend(
            f"{split}: image without COCO record: {p}" for p in sorted(observed - expected_paths)
        )
        counts[split] = {
            "images": len(coco["images"]),
            "annotations": len(coco["annotations"]),
            "readable": sum(r["split"] == split for r in records),
            "negative_images": sum(iid not in annotations for iid in images),
        }
        if (len(coco["images"]), len(coco["annotations"])) != (expected_images, expected_boxes):
            errors.append(f"{split}: publisher counts do not reconcile")

    file_groups = duplicate_groups(records, "sha256")
    pixel_groups = duplicate_groups(records, "rgb_sha256")
    ids_by_image = defaultdict(list)
    for row in records:
        ids_by_image[row["id"]].append(row["split"])
    id_overlaps = {str(k): v for k, v in ids_by_image.items() if len(set(v)) > 1}
    split_audit = {
        "file_duplicates": file_groups,
        "decoded_rgb_duplicates": pixel_groups,
        "cross_split_image_ids": id_overlaps,
        "published_test_farm": config["published_test_farm"],
        "farm_mapping_verified_independently": False,
        "local_source_metadata": "COCO image records do not provide per-image farm IDs.",
    }
    for label, groups in (("file", file_groups), ("decoded RGB", pixel_groups)):
        if any(g["cross_split"] for g in groups):
            errors.append(f"Unresolved cross-split {label} duplicates")
        if any(g["annotation_conflict"] for g in groups):
            errors.append(f"Conflicting detection labels on exact {label} duplicates")
    return (
        records,
        categories,
        {"counts": counts, "errors": errors, "warnings": warnings},
        split_audit,
    )


def select_for_detection(records: list, exclusions: dict, validation: dict) -> list:
    retained, removed = [], []
    for row in records:
        split, image_id = row["split"], row["id"]
        reason = exclusions.get(str(image_id)) if split == "train" else None
        if reason and not row["boxes"]:
            removed.append({"split": split, "image_id": image_id, "reason": reason})
        else:
            if not row["boxes"]:
                validation["errors"].append(f"{split}: unreviewed zero-box image {image_id}")
            retained.append(row)
    if {str(row["image_id"]) for row in removed} != set(exclusions):
        validation["errors"].append("Training exclusions do not match zero-box source images")
    validation["excluded_images"] = removed
    return retained
