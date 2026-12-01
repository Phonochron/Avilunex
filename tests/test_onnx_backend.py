import numpy as np
import pytest

from avilunex.inference.postprocessing import postprocess
from avilunex.inference.preprocessing import preprocess


def test_nms_and_coordinate_restoration():
    raw = np.array(
        [[[20, 21, 42], [25, 25, 44], [10, 10, 4], [10, 10, 4], [0.9, 0.8, 0.45]]], dtype=np.float32
    )
    (detection,) = postprocess(raw, (30, 50), 2, (4, 5), 0.45, 0.5, 150)
    assert detection.xyxy == (5.5, 7.5, 10.5, 12.5)
    assert detection.class_id == 0
    assert postprocess(raw, (30, 50), 2, (4, 5), 0.99, 0.5, 150) == []


def test_invalid_raw_tensors():
    with pytest.raises(ValueError, match="Invalid raw"):
        postprocess(np.full((1, 5, 2), np.nan), (30, 50), 1, (0, 0), 0.45, 0.5, 150)


def test_export_graph_and_provider():
    import json

    from avilunex.inference.backend import RUNTIME
    from avilunex.inference.onnx_backend import OnnxBackend
    from avilunex.training.config import ROOT

    path = ROOT / json.loads(RUNTIME.read_text())["onnx"]
    if not path.exists():
        pytest.skip("Local ONNX artifact unavailable")
    onnx = pytest.importorskip("onnx")
    ort = pytest.importorskip("onnxruntime")
    onnx.checker.check_model(str(path), full_check=True)
    model = OnnxBackend(path, "cpu", 1)
    assert model.raw(preprocess(np.zeros((17, 29, 3), np.uint8), 640)[0]).shape == (1, 5, 8400)
    if "CUDAExecutionProvider" not in ort.get_available_providers():
        with pytest.raises(RuntimeError, match="provider unavailable"):
            OnnxBackend(path, "cuda", 1)


def test_onnx_checksum_mismatch(tmp_path, monkeypatch):
    pytest.importorskip("onnxruntime")
    from avilunex.inference import onnx_backend

    model = tmp_path / "model.onnx"
    model.write_bytes(b"invalid")
    model.with_suffix(".json").write_text('{"source_sha256":"expected","onnx_sha256":"wrong"}')
    monkeypatch.setattr(
        onnx_backend,
        "load_selected",
        lambda: ({"selected": {"checkpoint_sha256": "expected"}}, model),
    )
    with pytest.raises(ValueError, match="identity"):
        onnx_backend.OnnxBackend(model, "cpu", 1)
