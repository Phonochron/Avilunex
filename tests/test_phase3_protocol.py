"""Check that held-out access requires a frozen selection."""

import runpy
from pathlib import Path

import pytest


def test_missing_freeze_prevents_test_access(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    script = Path(__file__).resolve().parents[1] / "scripts/evaluate_final_model.py"
    verifier = runpy.run_path(str(script))["load_freeze"]
    monkeypatch.setitem(verifier.__globals__, "ROOT", tmp_path)
    with pytest.raises(FileNotFoundError, match="selection_report"):
        verifier({})


def test_perturbations_preserve_geometry(tmp_path: Path):
    cv2 = pytest.importorskip("cv2")
    np = pytest.importorskip("numpy")
    from avilunex.evaluation.robustness import perturb

    image = np.zeros((12, 15, 3), dtype=np.uint8)
    image[6, 7] = 200
    path = tmp_path / "fixture.png"
    cv2.imencode(".png", image)[1].tofile(path)
    dark = perturb(path, "brightness")
    blurred = perturb(path, "blur")
    assert dark.shape == blurred.shape == image.shape
    assert np.max(dark) == 130
    assert 0 < np.max(blurred) < 200
