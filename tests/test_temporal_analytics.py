import pytest

from avilunex.video.temporal import Temporal, distribution_change


def grid(counts):
    return {"rows": 1, "columns": len(counts), "counts": [counts], "total": sum(counts)}


def result(counts, truncated=False):
    zones = grid(counts)
    return {
        "counting": {"visible_count": zones["total"], "possible_truncation": truncated},
        "grid": zones,
        "concentration": {"status": "OK" if zones["total"] else "INSUFFICIENT_DATA", "index": 0.5},
    }


def test_sample_statistics_and_rolling_ignore_failure():
    tracker = Temporal(2)
    assert tracker.add(result([2, 0]), 0)["count_change"] is None
    tracker.failed += 1
    second = tracker.add(result([0, 4], True), 2)
    assert second["rolling_count"] == 3
    assert second["distribution_change"] == 1 and second["previous_valid_delta_seconds"] == 2
    third = tracker.add(result([0, 0]), 3)
    assert third["rolling_count"] == 2 and third["distribution_change"] is None
    summary = tracker.summary()
    counts = summary["counting"]
    assert counts["mean"] == counts["median"] == 2
    assert counts["population_stddev"] == pytest.approx((8 / 3) ** 0.5)
    assert (counts["minimum"], counts["maximum"], counts["peak_timestamp_seconds"]) == (0, 4, 2)
    assert counts["failed_frames"] == counts["truncation_frames"] == 1
    assert summary["concentration"]["samples"] == 2


def test_distribution_edge_cases():
    assert distribution_change(grid([1, 1]), grid([2, 2])) == 0
    assert distribution_change(grid([1, 0]), grid([0, 1])) == 1
    assert distribution_change(grid([1, 1]), grid([0, 0])) is None
    assert distribution_change(grid([1, 1]), grid([1, 1, 1])) is None
