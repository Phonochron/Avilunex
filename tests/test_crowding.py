import pytest

from avilunex.analytics.crowding import concentration
from avilunex.analytics.schemas import Settings


@pytest.mark.parametrize(
    ("counts", "score", "status"),
    [
        ([5, 5], 0, "OK"),
        ([10, 0], 1, "OK"),
        ([1, 0], 1, "INSUFFICIENT_DATA"),
        ([0, 0], None, "INSUFFICIENT_DATA"),
    ],
)
def test_concentration(counts, score, status):
    grid = {
        "counts": [counts],
        "rows": 1,
        "columns": 2,
        "total": sum(counts),
        "peak_count": max(counts),
        "peak_share": 0,
        "occupied_ratio": 0,
    }
    result = concentration(grid, 10)
    assert result["index"] == score
    assert result["status"] == status


def test_single_cell_is_invalid():
    with pytest.raises(ValueError, match="at least two"):
        Settings(rows=1, columns=1)
    with pytest.raises(ValueError, match="at least two"):
        concentration({"rows": 1, "columns": 1}, 10)
