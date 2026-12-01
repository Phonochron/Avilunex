import pytest

from avilunex.analytics.counting import summarize
from avilunex.evaluation.counting import count_errors
from avilunex.inference.result_adapter import adapt


def test_visible_count_and_statistics():
    items = adapt([(0, 0, 1, 1, 0.5, 0), (0, 1, 1, 2, 0.75, 0)], 2, 2, {0: "Chicken"})
    empty = summarize([], 2, "model")
    assert empty["visible_count"] == 0
    assert all(
        empty[key] is None for key in ("min_confidence", "max_confidence", "mean_confidence")
    )
    assert summarize(items[:1], 2, "model")["mean_confidence"] == 0.5
    result = summarize(items, 2, "model")
    assert result["visible_count"] == 2 and result["possible_truncation"]
    assert (result["min_confidence"], result["mean_confidence"], result["max_confidence"]) == (
        0.5,
        0.625,
        0.75,
    )


def test_count_error_fixture():
    result, rows = count_errors({1: 2, 2: 3}, {1: 1, 2: 5})
    assert result["mae"] == 1.5
    assert result["bias"] == 0.5
    assert result["rmse"] == pytest.approx(2.5**0.5)
    assert [row["signed_error"] for row in rows] == [-1, 2]
