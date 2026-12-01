"""Render optional overlays without mutating the source image."""

import numpy as np
from PIL import Image, ImageDraw

from avilunex.analytics.schemas import Detection, Settings


def overlays(
    bgr: np.ndarray,
    detections: list[Detection],
    grid: dict,
    normalized: np.ndarray,
    settings: Settings,
) -> dict[str, Image.Image]:
    import cv2

    original = Image.fromarray(bgr[:, :, ::-1])
    annotated = original.copy()
    draw = ImageDraw.Draw(annotated)
    for item in detections:
        draw.rectangle(item.xyxy, outline="#34dc90", width=2)
        draw.circle(item.center, radius=2, fill="#34dc90")
        if settings.confidence_labels:
            draw.text(item.xyxy[:2], f"{item.confidence:.2f}", fill="white", stroke_width=1)
    grid_image = annotated.copy()
    draw = ImageDraw.Draw(grid_image)
    width, height = original.size
    for fraction in grid["x_edges"][1:-1]:
        x = round(fraction * width)
        draw.line((x, 0, x, height), fill="white", width=2)
    for fraction in grid["y_edges"][1:-1]:
        y = round(fraction * height)
        draw.line((0, y, width, y), fill="white", width=2)
    for r, row in enumerate(grid["counts"]):
        for c, count in enumerate(row):
            anchor = (c * width / grid["columns"] + 3, r * height / grid["rows"] + 3)
            draw.text(anchor, str(count), fill="white", stroke_width=1)
    intensity = cv2.resize(normalized, (width, height), interpolation=cv2.INTER_LINEAR)
    pixels = np.rint(intensity * 255).astype(np.uint8)
    colors = cv2.applyColorMap(pixels, cv2.COLORMAP_INFERNO)[:, :, ::-1]
    heatmap = Image.fromarray(colors)
    alpha = Image.fromarray(np.rint(pixels * settings.opacity).astype(np.uint8))
    return {
        "annotated.jpg": annotated,
        "grid_overlay.jpg": grid_image,
        "density_heatmap.jpg": heatmap,
        "density_overlay.jpg": Image.composite(heatmap, original, alpha),
    }
