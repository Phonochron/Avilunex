"""Select one explicit detector for the analytics contract."""

import json

import numpy as np

from avilunex.analytics.engine import ImageDetector
from avilunex.training.config import ROOT

RUNTIME = ROOT / "configs/inference/runtime.yaml"


def create_detector(backend: str, device: str) -> ImageDetector:
    if backend not in {"pytorch", "onnx"} or device not in {"cpu", "cuda"}:
        raise ValueError("Unsupported inference backend or device")
    config = json.loads(RUNTIME.read_text(encoding="utf-8"))
    if backend == "pytorch":
        from avilunex.inference.pytorch_backend import PyTorchBackend

        detector = PyTorchBackend(device, config["cpu_threads"])
        size = detector.metadata["inference"]["imgsz"]
        detector.detect(np.zeros((size, size, 3), dtype=np.uint8))
        return detector
    from avilunex.inference.onnx_backend import OnnxBackend

    return OnnxBackend(ROOT / config["onnx"], device, config["cpu_threads"])
