"""Load and reuse the frozen Phase 3 PyTorch detector."""

import json
from pathlib import Path
from time import perf_counter

import numpy as np

from avilunex.analytics.schemas import Detection
from avilunex.inference.result_adapter import adapt
from avilunex.repository import ROOT, sha256

SELECTION = ROOT / "configs/experiments/selected_model.yaml"


def read_selected() -> dict:
    config = json.loads(SELECTION.read_text(encoding="utf-8"))
    selected = config["selected"]
    metadata = config["inference_metadata"]
    if (
        metadata["precision"] != "FP32"
        or metadata["preprocessing"]["rect"] is not False
        or selected["end_to_end"] is not False
        or config["class_names"] != {"0": "Chicken"}
    ):
        raise ValueError("Unsupported frozen inference contract")
    return config


def load_selected() -> tuple[dict, Path]:
    config = read_selected()
    selected = config["selected"]
    checkpoint = (ROOT / selected["checkpoint"].replace("\\", "/")).resolve()
    if not checkpoint.is_relative_to(ROOT / "artifacts"):
        raise ValueError("Frozen checkpoint must be within the artifacts directory")
    if sha256(checkpoint) != selected["checkpoint_sha256"]:
        raise ValueError("Frozen checkpoint checksum mismatch")
    return config, checkpoint


class Detector:
    def __init__(self, device: str = "cpu") -> None:
        if device not in {"cpu", "cuda"}:
            raise ValueError("Device must be cpu or cuda")
        config, checkpoint = load_selected()
        import torch
        import ultralytics

        if config["inference_metadata"]["preprocessing"]["backend"] != (
            f"Ultralytics {ultralytics.__version__}"
        ):
            raise RuntimeError("Ultralytics runtime differs from the frozen configuration")
        if device == "cuda" and not torch.cuda.is_available():
            raise RuntimeError("CUDA requested but unavailable")
        selected = config["selected"]
        self.device = "cuda:0" if device == "cuda" else "cpu"
        self._synchronize = torch.cuda.synchronize if device == "cuda" else None
        self.classes = {int(key): value for key, value in config["class_names"].items()}
        self._options = {
            "imgsz": selected["imgsz"],
            "conf": selected["confidence"],
            "iou": selected["nms_iou"],
            "max_det": selected["max_det"],
            "rect": False,
            "half": False,
            "batch": 1,
        }
        self.metadata = {
            "model_id": config["inference_metadata"]["model_id"],
            "checkpoint_sha256": selected["checkpoint_sha256"],
            "dataset_manifest_sha256": config["dataset_manifest_sha256"],
            "inference": self._options.copy(),
            "class_names": config["class_names"],
            "device": self.device,
        }
        self._model = ultralytics.YOLO(str(checkpoint), task="detect")
        if self._model.names != self.classes:
            raise RuntimeError("Checkpoint class mapping differs from the frozen configuration")

    def detect(self, image: np.ndarray) -> tuple[list[Detection], dict[str, float]]:
        started = perf_counter()
        (result,) = self._model.predict(image, device=self.device, verbose=False, **self._options)
        if self._synchronize:
            self._synchronize(self.device)
        actual_device = str(self._model.predictor.device)
        if actual_device != self.device:
            raise RuntimeError(f"Expected {self.device} inference, got {actual_device}")
        inferred = perf_counter()
        if result.orig_shape != image.shape[:2]:
            raise RuntimeError("Result dimensions differ from the input image")
        height, width = result.orig_shape
        detections = adapt(result.boxes.data.cpu().tolist(), width, height, self.classes)
        return detections, {
            "inference": 1000 * (inferred - started),
            "adaptation": 1000 * (perf_counter() - inferred),
            "preprocessing": float(result.speed["preprocess"]),
            "model_only": float(result.speed["inference"]),
            "postprocessing": float(result.speed["postprocess"]),
        }
