"""Run the verified FP32 ONNX artifact without importing torch."""

import json
import os
from pathlib import Path
from time import perf_counter

import numpy as np

from avilunex.analytics.schemas import Detection
from avilunex.inference.detector import load_selected, read_selected
from avilunex.inference.postprocessing import postprocess
from avilunex.inference.preprocessing import preprocess
from avilunex.repository import ROOT, sha256


def verify_provisioned(path: Path) -> dict:
    frozen = read_selected()
    evidence = json.loads(
        (ROOT / "reports/optimization/runtime_selection.json").read_text(encoding="utf-8")
    )["export"]
    manifest = json.loads(path.with_suffix(".json").read_text(encoding="utf-8"))
    if (
        evidence["source_sha256"] != frozen["selected"]["checkpoint_sha256"]
        or manifest["source_sha256"] != evidence["source_sha256"]
        or manifest["onnx_sha256"] != evidence["onnx_sha256"]
        or sha256(path) != evidence["onnx_sha256"]
    ):
        raise ValueError("Provisioned ONNX artifact identity mismatch")
    return manifest


class OnnxBackend:
    def __init__(self, path: Path, device: str, threads: int, *, provisioned: bool = False) -> None:
        import onnxruntime as ort

        frozen = read_selected() if provisioned else load_selected()[0]
        selected = frozen["selected"]
        if provisioned:
            manifest = verify_provisioned(path)
        else:
            manifest = json.loads(path.with_suffix(".json").read_text(encoding="utf-8"))
            if manifest["source_sha256"] != selected["checkpoint_sha256"] or manifest[
                "onnx_sha256"
            ] != sha256(path):
                raise ValueError("ONNX artifact identity mismatch")
        if device not in {"cpu", "cuda"}:
            raise ValueError("Unsupported ONNX device")
        provider = {"cpu": "CPUExecutionProvider", "cuda": "CUDAExecutionProvider"}[device]
        if provider not in ort.get_available_providers():
            raise RuntimeError(f"ONNX Runtime provider unavailable: {provider}")
        if device == "cuda" and hasattr(ort, "preload_dlls"):
            ort.preload_dlls(directory=os.getenv("AVILUNEX_ORT_DLL_DIR"))
        options = ort.SessionOptions()
        options.intra_op_num_threads = threads
        options.inter_op_num_threads = 1
        options.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
        profile = os.getenv("AVILUNEX_ORT_PROFILE")
        if profile:
            options.enable_profiling = True
            options.profile_file_prefix = profile
        providers = [(provider, {"use_tf32": "0"})] if device == "cuda" else [provider]
        self.session = ort.InferenceSession(str(path), sess_options=options, providers=providers)
        if self.session.get_providers()[0] != provider:
            raise RuntimeError(f"ONNX Runtime failed to activate {provider}")
        self.session.disable_fallback()
        self.size = selected["imgsz"]
        self.confidence = selected["confidence"]
        self.iou = selected["nms_iou"]
        self.max_det = selected["max_det"]
        (model_input,) = self.session.get_inputs()
        (model_output,) = self.session.get_outputs()
        if (
            model_input.shape != [1, 3, self.size, self.size]
            or model_input.type != "tensor(float)"
            or model_output.shape[:2] != [1, 5]
            or model_output.type != "tensor(float)"
        ):
            raise ValueError("Unsupported ONNX tensor contract")
        self.input_name, self.output_name = model_input.name, model_output.name
        self.metadata = {
            "backend": "onnx",
            "provider": provider,
            "providers": self.session.get_providers(),
            "provider_options": self.session.get_provider_options(),
            "device": "cuda:0" if device == "cuda" else "cpu",
            "threads": threads,
            "model_id": frozen["inference_metadata"]["model_id"],
            "checkpoint_sha256": selected["checkpoint_sha256"],
            "onnx_sha256": manifest["onnx_sha256"],
            "dataset_manifest_sha256": frozen["dataset_manifest_sha256"],
            "class_names": frozen["class_names"],
            "inference": {
                "imgsz": self.size,
                "conf": self.confidence,
                "iou": self.iou,
                "max_det": self.max_det,
                "rect": False,
                "half": False,
                "batch": 1,
            },
        }
        self.raw(np.zeros(model_input.shape, dtype=np.float32))

    def raw(self, tensor: np.ndarray) -> np.ndarray:
        return self.session.run([self.output_name], {self.input_name: tensor})[0]

    def detect(self, image: np.ndarray) -> tuple[list[Detection], dict[str, float]]:
        started = perf_counter()
        tensor, ratio, pad = preprocess(image, self.size)
        preprocessed = perf_counter()
        output = self.raw(tensor)
        inferred = perf_counter()
        detections = postprocess(
            output, image.shape[:2], ratio, pad, self.confidence, self.iou, self.max_det
        )
        ended = perf_counter()
        return detections, {
            "inference": (ended - started) * 1000,
            "adaptation": 0.0,
            "preprocessing": (preprocessed - started) * 1000,
            "model_only": (inferred - preprocessed) * 1000,
            "postprocessing": (ended - inferred) * 1000,
        }
