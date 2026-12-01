import pytest

from avilunex.inference.result_adapter import adapt


def test_original_coordinates_and_class_filter():
    boxes = [(-0.0001, 2, 100.0001, 20, 0.7, 0), (1, 2, 3, 4, 0.9, 1)]
    (item,) = adapt(boxes, 100, 50, {0: "Chicken"})
    assert item.xyxy == (0, 2, 100, 20)
    assert item.center == (50, 11)
    assert (item.width, item.height) == (100, 18)
    assert adapt([], 100, 50, {0: "Chicken"}) == []


@pytest.mark.parametrize(
    "box",
    [
        (0, 0, 0, 2, 0.5, 0),
        (0, 0, 101, 2, 0.5, 0),
        (0, 0, 2, 2, 1.1, 0),
        (float("nan"), 0, 2, 2, 0.5, 0),
        (0, 0, 2, 2, 0.5, 0.5),
    ],
)
def test_invalid_detection(box):
    with pytest.raises(ValueError):
        adapt([box], 100, 50, {0: "Chicken"})
