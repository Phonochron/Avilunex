import json

import pytest
from PIL import Image

from avilunex.analytics.engine import Engine
from avilunex.analytics.schemas import Settings
from avilunex.inference import detector
from avilunex.inference.result_adapter import adapt


class Stub:
    def __init__(self):
        self.metadata = {"model_id": "fixture", "inference": {"max_det": 1}}

    def detect(self, image):
        assert tuple(image[0, 0]) == (3, 2, 1)
        return adapt([(0, 0, 2, 2, 0.8, 0)], 10, 8, {0: "Chicken"}), {}


def test_result_and_overlays(tmp_path):
    pytest.importorskip("cv2")
    path = tmp_path / "fixture.png"
    Image.new("RGB", (10, 8), (1, 2, 3)).save(path)
    original = path.read_bytes()
    result, raw, images = Engine(Stub(), Settings()).analyze(path, visualize=True)
    assert result["grid"]["total"] == result["counting"]["visible_count"] == 1
    assert result["schema_version"] == "1.0" and result["warnings"]
    json.dumps(result, allow_nan=False)
    assert raw.sum() == pytest.approx(1) and len(images) == 4
    assert all(image.size == (10, 8) for image in images.values())
    assert path.read_bytes() == original


def test_invalid_image_and_inference_error(tmp_path, monkeypatch):
    path = tmp_path / "fixture.png"
    path.write_text("broken")
    stub = Stub()
    engine = Engine(stub, Settings())
    with pytest.raises(OSError):
        engine.analyze(path)
    Image.new("RGB", (10, 8)).save(path)

    def fail(_):
        raise RuntimeError("inference failed")

    monkeypatch.setattr(stub, "detect", fail)
    with pytest.raises(RuntimeError, match="inference failed"):
        engine.analyze(path)


def test_frozen_settings_and_checkpoint_identity(tmp_path, monkeypatch):
    config = json.loads(detector.SELECTION.read_text())
    with pytest.raises(TypeError):
        Settings(confidence=0.9)
    monkeypatch.setattr(detector, "ROOT", tmp_path)
    monkeypatch.setattr(detector, "SELECTION", tmp_path / "selection.yaml")
    checkpoint = tmp_path / "artifacts/model.pt"
    checkpoint.parent.mkdir()
    checkpoint.write_bytes(b"fixture")
    config["selected"]["checkpoint"] = "artifacts\\model.pt"
    detector.SELECTION.write_text(json.dumps(config))
    with pytest.raises(ValueError, match="checksum"):
        detector.load_selected()
    config["selected"]["checkpoint_sha256"] = detector.sha256(checkpoint)
    detector.SELECTION.write_text(json.dumps(config))
    loaded, path = detector.load_selected()
    assert path == checkpoint
    assert (loaded["selected"]["confidence"], loaded["selected"]["nms_iou"]) == (0.45, 0.5)
