"""Deterministic validation perturbations that preserve image geometry."""

from pathlib import Path


def perturb(path: Path, kind: str):
    import cv2
    import numpy as np

    image = cv2.imdecode(np.fromfile(path, dtype=np.uint8), cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError(f"Cannot decode image: {path}")
    if kind == "brightness":
        return (image * 0.65).astype(np.uint8)
    if kind == "blur":
        return cv2.GaussianBlur(image, (7, 7), sigmaX=1.5)
    raise ValueError(f"Unknown perturbation: {kind}")
