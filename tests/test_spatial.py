from avilunex.analytics.spatial import cell, grid
from avilunex.inference.result_adapter import adapt


def test_counts_ties_and_order_in_rectangular_grid():
    a, b = adapt([(0, 0, 2, 2, 1, 0), (99, 49, 100, 50, 1, 0)], 100, 50, {0: "Chicken"})
    result = grid([a, b, a, b], 100, 50, 2, 3)
    assert result == grid([b, b, a, a], 100, 50, 2, 3)
    assert result["counts"] == [[2, 0, 0], [0, 0, 2]]
    assert result["total"] == 4
    assert result["peak_zones"] == [[0, 0], [1, 2]]
    assert result["peak_share"] == 0.5
    assert cell(100, 50, 100, 50, 2, 3) == (1, 2)
    assert grid([], 100, 50, 2, 3)["peak_zones"] == []
