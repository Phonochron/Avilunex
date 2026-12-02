import json

import pytest

from avilunex.inference.onnx_backend import verify_provisioned
from avilunex.training.config import ROOT, sha256


def test_requires_frozen_onnx_identity(tmp_path):
    model = tmp_path / "selected.onnx"
    with pytest.raises(FileNotFoundError):
        verify_provisioned(model)
    model.write_bytes(b"an unrelated local artifact")
    manifest = json.loads(
        (ROOT / "reports/optimization/runtime_selection.json").read_text(encoding="utf-8")
    )["export"]
    model.with_suffix(".json").write_text(json.dumps(manifest), encoding="utf-8")
    with pytest.raises(ValueError, match="identity mismatch"):
        verify_provisioned(model)
    manifest["onnx_sha256"] = sha256(model)
    model.with_suffix(".json").write_text(json.dumps(manifest), encoding="utf-8")
    with pytest.raises(ValueError, match="identity mismatch"):
        verify_provisioned(model)


def test_portfolio_readiness_requires_provisioned_model(api_factory, tmp_path):
    from avilunex.inference.backend import create_detector

    def missing():
        return create_detector("onnx", "cpu", tmp_path / "missing.onnx")

    with api_factory(missing, demo=("https://testserver", "local-test-access-code")) as client:
        assert client.get("/health").status_code == 200
        assert client.get("/ready").status_code == 503
