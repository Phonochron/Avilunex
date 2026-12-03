import json

import pytest

from avilunex.evaluation.selection import eligible, score
from avilunex.training.config import ROOT


@pytest.fixture
def rubric():
    return json.loads((ROOT / "configs/experiments/model_selection_rubric.yaml").read_text())


def test_score_prefers_lower_count_error_and_rejects_missing_data(rubric):
    metrics = {name: value for name, value in rubric["normalization"]["scales"].items()}
    metrics.update(map50=0.98, map50_95=0.90, fixed_point_f1=0.94)
    assert score({**metrics, "mae": 1.0}, rubric)["total"] > score(metrics, rubric)["total"]
    assert eligible(metrics, metrics, rubric)
    assert not eligible({**metrics, "fixed_point_f1": 0.90}, metrics, rubric)
    assert not eligible({**metrics, "fixed_point_f1": None}, metrics, rubric)
    del metrics["cpu_pipeline_p95_ms"]
    assert not eligible(metrics, metrics, rubric)
    with pytest.raises(ValueError, match="cpu_pipeline_p95_ms"):
        score(metrics, rubric)
