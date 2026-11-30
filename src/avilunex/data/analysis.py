"""Summarize development splits and draw original COCO boxes."""

import csv
import random
from pathlib import Path

import matplotlib
import numpy as np
from PIL import Image, ImageDraw

matplotlib.use("Agg")
from matplotlib import pyplot as plt


def development_metrics(rows: list) -> dict:
    boxes = np.asarray(
        [(x, y, w, h, r["width"], r["height"]) for r in rows for _, x, y, w, h in r["boxes"]]
    )
    x, y, w, h, width, height = boxes.T
    return {
        "image_width_px": [r["width"] for r in rows],
        "image_height_px": [r["height"] for r in rows],
        "image_aspect_ratio": [r["width"] / r["height"] for r in rows],
        "chickens_per_image": [len(r["boxes"]) for r in rows],
        "box_width_px": w,
        "box_height_px": h,
        "box_area_px": w * h,
        "box_aspect_ratio": w / h,
        "relative_box_area": w * h / (width * height),
        "relative_box_width": w / width,
        "relative_box_height": h / height,
        "center_x": (x + w / 2) / width,
        "center_y": (y + h / 2) / height,
        "small_box_native": (w * h < 32**2).astype(int),
    }


def overlap_count(row: dict) -> int:
    boxes = np.asarray([box[1:] for box in row["boxes"]])
    if len(boxes) < 2:
        return 0
    starts = boxes[:, :2]
    ends = starts + boxes[:, 2:]
    left = np.maximum(starts[:, None, :], starts[None, :, :])
    right = np.minimum(ends[:, None, :], ends[None, :, :])
    return int(np.count_nonzero(np.triu(np.all(right > left, axis=2), k=1)))


def sample_images(rows: list, seed: int = 42) -> list:
    shuffled = random.Random(seed).sample(rows, len(rows))
    by_count = sorted(shuffled, key=lambda r: len(r["boxes"]))
    by_area = sorted(
        (r for r in shuffled if r["boxes"]),
        key=lambda r: (
            np.median([w * h for _, _, _, w, h in r["boxes"]]) / (r["width"] * r["height"])
        ),
    )
    groups = [
        ("low count", by_count[: max(2, len(rows) // 10)]),
        ("high count", by_count[-max(2, len(rows) // 10) :]),
        ("small boxes", by_area[: max(2, len(by_area) // 10)]),
        ("large boxes", by_area[-max(2, len(by_area) // 10) :]),
        ("overlapping boxes", sorted(by_count[-64:], key=overlap_count, reverse=True)[:8]),
        ("varied conditions (review)", shuffled),
    ]
    selected, seen = [], set()
    for label, group in groups:
        candidates = [group[0], group[-1], *group] if group else []
        count = 0
        for row in candidates:
            if row["id"] not in seen:
                selected.append((label, row))
                seen.add(row["id"])
                count += 1
                if count == 2:
                    break
    return selected


def summarize(raw: Path, records: list, reports: Path) -> None:
    fig, axes = plt.subplots(2, 2, figsize=(9, 7), layout="constrained")
    with (reports / "dataset_statistics.csv").open("w", newline="", encoding="utf-8") as out:
        writer = csv.writer(out)
        writer.writerow(
            ["split", "metric", "n", "mean", "min", "p10", "median", "p90", "p95", "max"]
        )
        for i, split in enumerate(("train", "val")):
            rows = [r for r in records if r["split"] == split]
            if not rows or not any(r["boxes"] for r in rows):
                continue
            metrics = development_metrics(rows)
            for name, values in metrics.items():
                writer.writerow(
                    [
                        split,
                        name,
                        len(values),
                        np.mean(values),
                        *np.percentile(values, [0, 10, 50, 90, 95, 100]),
                    ]
                )
            axes[0, 0].hist(
                metrics["chickens_per_image"], bins=25, density=True, alpha=0.5, label=split
            )
            axes[0, 1].hist(
                metrics["relative_box_area"],
                bins=np.geomspace(1e-7, 1, 42),
                density=True,
                alpha=0.5,
                label=split,
            )
            histogram = axes[1, i].hist2d(
                metrics["center_x"], metrics["center_y"], bins=20, range=[[0, 1], [0, 1]]
            )
            fig.colorbar(histogram[3], ax=axes[1, i], label="Annotations")
            axes[1, i].invert_yaxis()
            axes[1, i].set(
                title=f"{split} box centers", xlabel="Normalized x", ylabel="Normalized y"
            )

            samples = sample_images(rows)
            sheet = Image.new("RGB", (1200, 240 * ((len(samples) + 2) // 3)), "white")
            for j, (label, row) in enumerate(samples):
                with Image.open(raw / row["source"]) as original:
                    image = original.convert("RGB")
                draw = ImageDraw.Draw(image)
                for _, x, y, w, h in row["boxes"]:
                    draw.rectangle((x, y, x + w, y + h), outline="lime", width=3)
                image.thumbnail((390, 210))
                left, top = j % 3 * 400, j // 3 * 240
                sheet.paste(image, (left, top))
                ImageDraw.Draw(sheet).text(
                    (left, top + 211),
                    f"{label} | ID {row['id']} | {len(row['boxes'])} boxes",
                    fill="black",
                )
            sheet.save(reports / f"samples_{split}.jpg", quality=90)
    axes[0, 0].set(
        title="Visible chickens per image", xlabel="Annotations per image", ylabel="Density"
    )
    axes[0, 1].set(
        title="Relative box area", xlabel="Fraction of image area", xscale="log", ylabel="Density"
    )
    for axis in axes[0]:
        axis.legend()
    fig.savefig(reports / "development_distributions.png", dpi=120)
    plt.close(fig)
