"""Single-class YOLO outputs to original-image detections."""

import numpy as np

from avilunex.analytics.schemas import Detection
from avilunex.inference.result_adapter import adapt


def postprocess(
    output: np.ndarray,
    shape: tuple[int, int],
    ratio: float,
    padding: tuple[int, int],
    confidence: float,
    iou: float,
    max_det: int,
) -> list[Detection]:
    if output.ndim != 3 or output.shape[:2] != (1, 5) or not np.isfinite(output).all():
        raise ValueError("Invalid raw YOLO output")
    raw = output[0].T
    scores = raw[:, 4]
    if np.any((scores < 0) | (scores > 1)):
        raise ValueError("Invalid YOLO confidence values")
    idx = np.flatnonzero(scores > confidence)
    xywh = raw[idx, :4]
    boxes = np.column_stack((xywh[:, :2] - xywh[:, 2:] / 2, xywh[:, :2] + xywh[:, 2:] / 2))
    if np.any(xywh[:, 2:] <= 0):
        raise ValueError("Invalid raw YOLO box dimensions")
    scores = scores[idx]
    order = np.argsort(-scores, kind="stable")[:30000]
    area = (boxes[:, 2] - boxes[:, 0]) * (boxes[:, 3] - boxes[:, 1])
    keep = []
    while len(order) and len(keep) < max_det:
        index, remaining = order[0], order[1:]
        keep.append(index)
        overlap = np.minimum(boxes[index, 2:], boxes[remaining, 2:]) - np.maximum(
            boxes[index, :2], boxes[remaining, :2]
        )
        intersection = np.maximum(0, overlap).prod(axis=1)
        union = area[index] + area[remaining] - intersection
        order = remaining[intersection <= iou * union]
    selected = boxes[keep]
    selected -= np.asarray([*padding, *padding], dtype=np.float32)
    selected /= ratio
    height, width = shape
    selected = np.clip(selected, 0, np.asarray([width, height, width, height]))
    rows = [
        (*box.tolist(), float(scores[index]), 0) for box, index in zip(selected, keep, strict=True)
    ]
    return adapt(rows, width, height, {0: "Chicken"})
