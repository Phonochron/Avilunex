import pytest

from avilunex.video.sampling import Sampler
from avilunex.video.schemas import VideoSettings


@pytest.mark.parametrize(
    ("source", "target", "expected"),
    [
        (6, 2, [0, 3, 6, 9]),
        (7.5, 0.75, [0, 10]),
        (7.5, 2, [0, 4, 8]),
        (6, 60, list(range(12))),
        (6, None, list(range(12))),
    ],
)
def test_rate_selection(source, target, expected):
    sampler = Sampler(target)
    assert [i for i in range(12) if sampler.select(i / source)] == expected
    assert Sampler(0.5).select(100)


@pytest.mark.parametrize("fps", [0, -1, float("nan"), float("inf")])
def test_invalid_rate(fps):
    with pytest.raises(ValueError):
        VideoSettings(analysis_fps=fps)
