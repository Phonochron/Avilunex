"""Adapt original-image XYXY predictions without further NMS."""

from collections.abc import Iterable
from math import isfinite

from avilunex.analytics.schemas import Detection


def adapt(
    boxes: Iterable[tuple], width: int, height: int, classes: dict[int, str]
) -> list[Detection]:
    if width <= 0 or height <= 0:
        raise ValueError("Image dimensions must be positive")
    detections = []
    for index, (x1, y1, x2, y2, confidence, class_id) in enumerate(boxes):
        if not isfinite(class_id) or int(class_id) != class_id:
            raise ValueError(f"Invalid class ID at detection {index}")
        if class_id not in classes:
            continue
        if not all(map(isfinite, (x1, y1, x2, y2, confidence))) or not 0 <= confidence <= 1:
            raise ValueError(f"Invalid numeric values at detection {index}")
        for coord, bound in ((x1, width), (x2, width), (y1, height), (y2, height)):
            if not -0.001 <= coord <= bound + 0.001:
                raise ValueError(f"Out-of-image coordinate at detection {index}")
        x1, x2 = (min(width, max(0.0, value)) for value in (x1, x2))
        y1, y2 = (min(height, max(0.0, value)) for value in (y1, y2))
        if x1 >= x2 or y1 >= y2:
            raise ValueError(f"Nonpositive box at detection {index}")
        detections.append(
            Detection(
                int(class_id),
                classes[class_id],
                confidence,
                (x1, y1, x2, y2),
                ((x1 + x2) / 2, (y1 + y2) / 2),
                x2 - x1,
                y2 - y1,
            )
        )
    return detections
