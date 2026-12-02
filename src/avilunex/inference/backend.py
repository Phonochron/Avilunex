"""Select one explicit detector for the analytics contract."""

import json
from pathlib import Path

import numpy as np

from avilunex.analytics.engine import ImageDetector
from avilunex.repository import ROOT

RUNTIME = ROOT / "configs/inference/runtime.yaml"


def create_detector(backend: str, device: str, model: Path | None = None) -> ImageDetector:
    if backend not in {"pytorch", "onnx"} or device not in {"cpu", "cuda"}:
        raise ValueError("Unsupported inference backend or device")
    config = json.loads(RUNTIME.read_text(encoding="utf-8"))
    if backend == "pytorch":
        if model is not None:
            raise ValueError("The explicit artifact path requires the ONNX backend")
        from avilunex.inference.pytorch_backend import PyTorchBackend

        detector = PyTorchBackend(device, config["cpu_threads"])
        size = detector.metadata["inference"]["imgsz"]
        detector.detect(np.zeros((size, size, 3), dtype=np.uint8))
        return detector
    from avilunex.inference.onnx_backend import OnnxBackend

    return OnnxBackend(
        model if model is not None else ROOT / config["onnx"],
        device,
        config["cpu_threads"],
        provisioned=model is not None,
    )
