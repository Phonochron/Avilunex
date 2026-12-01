"""Summarize retained visible chicken detections."""

from statistics import fmean

from avilunex.analytics.schemas import Detection


def summarize(detections: list[Detection], max_det: int, model_id: str) -> dict:
    scores = [item.confidence for item in detections]
    return {
        "visible_count": len(scores),
        "mean_confidence": fmean(scores) if scores else None,
        "min_confidence": min(scores, default=None),
        "max_confidence": max(scores, default=None),
        "possible_truncation": len(scores) >= max_det,
        "model_id": model_id,
    }
