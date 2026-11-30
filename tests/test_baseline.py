import json

import pytest

from avilunex.evaluation.counting import count_errors
from avilunex.training.config import dataset_root, load_config


def test_baseline_config(tmp_path):
    config = load_config()
    assert config["train"]["device"] == 0
    assert config["train"]["max_det"] == 150
    config["train"]["batch"] = 0
    path = tmp_path / "bad.yaml"
    path.write_text(json.dumps(config))
    with pytest.raises(ValueError, match="batch"):
        load_config(path)


def test_dataset_resolution(tmp_path):
    folder = tmp_path / "data"
    folder.mkdir()
    (folder / "dataset.yaml").touch()
    assert dataset_root("data/dataset.yaml", tmp_path) == folder
    with pytest.raises(ValueError, match="inside"):
        dataset_root("../dataset.yaml", tmp_path)


def test_count_metrics_with_empty_detections_and_zero_ground_truth():
    metrics, rows = count_errors({3: 1, 2: 0, 1: 2}, {1: 0, 3: 1, 2: 1})
    assert [row["image_id"] for row in rows] == [1, 2, 3]
    assert metrics["mae"] == 1
    assert metrics["rmse"] == pytest.approx((5 / 3) ** 0.5)
    assert metrics["bias"] == pytest.approx(-1 / 3)
    assert metrics["exact_accuracy"] == pytest.approx(1 / 3)
    assert metrics["underestimated"] == metrics["overestimated"] == 1


@pytest.mark.parametrize(
    ("truth", "predictions"),
    [({}, {}), ({1: 2}, {}), ({1: 2}, {2: 2}), ({1: -1}, {1: 0}), ({1: 0}, {1: 0.5})],
)
def test_count_metrics_reject_invalid_inputs(truth, predictions):
    with pytest.raises(ValueError):
        count_errors(truth, predictions)
