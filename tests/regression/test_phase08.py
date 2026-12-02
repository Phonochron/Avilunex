import json
import subprocess
from pathlib import Path

import pytest
from PIL import Image


@pytest.mark.parametrize("orientation", [2, 6])
def test_exif_and_zero_detection(api_factory, tmp_path, orientation):
    path = tmp_path / "still.jpg"
    exif = Image.Exif()
    exif[274] = orientation
    Image.new("RGB", (19, 31)).save(path, exif=exif)
    with api_factory() as client:
        response = client.post(
            "/api/v1/analyze/image", files={"file": ("still.jpg", path.read_bytes())}
        )
        assert response.status_code == 200
        result = response.json()
        assert result["exif_orientation"] == orientation
        assert result["counting"]["visible_count"] == result["grid"]["total"] == 0
        assert result["concentration"]["index"] is None


def test_imkh_rejection_cleans_upload(api_factory):
    with api_factory() as client:
        response = client.post(
            "/api/v1/analyze/video", files={"file": ("camera.mp4", b"IMKH" + bytes(32))}
        )
        assert response.status_code == 415
        assert "Export a readable MP4" in response.text
        assert not list(client.app.state.jobs.store.root.glob("*/upload.*"))


def test_unavailable_codec_returns_actionable_error(api_factory, video_fixture, monkeypatch):
    from avilunex.api.services import video_service

    def unsupported_codec(_path):
        raise ValueError("Decoder cannot initialize this codec")

    monkeypatch.setattr(video_service, "Decoder", unsupported_codec)
    with api_factory() as client:
        media = video_fixture().read_bytes()
        response = client.post("/api/v1/analyze/video", files={"file": ("sample.mp4", media)})
        assert response.status_code == 422
        assert "H.264" in response.text
        assert not list(client.app.state.jobs.store.root.glob("*/upload.*"))


def test_browser_export_timeout_removes_partial_file(tmp_path, monkeypatch):
    from avilunex.api.services import video_service

    def timeout(args, **_kwargs):
        Path(args[-1]).write_bytes(b"partial")
        raise subprocess.TimeoutExpired(args, 1)

    monkeypatch.setattr(video_service, "playback_encoder", lambda: "ffmpeg")
    monkeypatch.setattr(video_service.subprocess, "run", timeout)
    assert not video_service.browser_playback(tmp_path, 12, 2, 1)
    assert not (tmp_path / "playback.webm").exists()


@pytest.mark.parametrize("artifact", ["checkpoint", "onnx"])
def test_missing_model_keeps_liveness_but_blocks_readiness(
    api_factory, tmp_path, monkeypatch, artifact
):
    pytest.importorskip("onnxruntime")
    from avilunex.inference import detector, onnx_backend

    expected = "a" * 64
    selected = {"checkpoint": "artifacts/missing.pt", "checkpoint_sha256": expected}
    model = tmp_path / "missing.onnx"
    model.with_suffix(".json").write_text(
        json.dumps({"source_sha256": expected, "onnx_sha256": expected}), encoding="utf-8"
    )
    if artifact == "checkpoint":
        config = tmp_path / "selected.json"
        config.write_text(json.dumps({"selected": selected}), encoding="utf-8")
        monkeypatch.setattr(detector, "SELECTION", config)
        monkeypatch.setattr(detector, "ROOT", tmp_path)
    else:
        monkeypatch.setattr(onnx_backend, "load_selected", lambda: ({"selected": selected}, model))
    with api_factory(lambda: onnx_backend.OnnxBackend(model, "cpu", 1)) as client:
        assert client.get("/health").status_code == 200
        readiness = client.get("/ready")
        assert readiness.status_code == 503
        assert "missing" not in readiness.text
