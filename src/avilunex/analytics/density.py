"""Bounded Gaussian density maps in image coordinates."""

import numpy as np
from numpy.typing import NDArray

from avilunex.analytics.schemas import Detection, Settings
from avilunex.analytics.spatial import cell


def density(
    detections: list[Detection], width: int, height: int, settings: Settings
) -> tuple[NDArray, NDArray, dict]:
    import cv2

    scale = min(1.0, settings.density_size / max(width, height))
    rows, columns = max(1, round(height * scale)), max(1, round(width * scale))
    raw = np.zeros((rows, columns), dtype=np.float64)
    sigma = settings.sigma_fraction * min(rows, columns)
    for item in detections:
        row, column = cell(*item.center, width, height, rows, columns)
        raw[row, column] += 1
    if detections:
        raw = cv2.GaussianBlur(raw, (0, 0), sigmaX=sigma, borderType=cv2.BORDER_REFLECT)
        raw *= len(detections) / raw.sum()
    peak = float(raw.max())
    return (
        raw,
        raw / peak if peak else np.zeros_like(raw),
        {
            "rows": rows,
            "columns": columns,
            "sigma_map_pixels": sigma,
            "mass": float(raw.sum()),
            "peak": peak,
            "mean": float(raw.mean()),
            "normalization": "divide by per-image peak; all zeros when empty",
            "boundary": "reflect, then rescale total mass to visible count",
        },
    )
