"""Count errors for matched image IDs."""

import math
from statistics import fmean


def count_errors(truth: dict[int, int], predictions: dict[int, int]) -> tuple[dict, list[dict]]:
    if not truth or truth.keys() != predictions.keys():
        raise ValueError("Ground truth and predictions must cover the same nonempty image set")
    if any(
        type(count) is not int or count < 0
        for series in (truth, predictions)
        for count in series.values()
    ):
        raise ValueError("Counts must be nonnegative integers")
    rows = []
    for key in sorted(truth):
        error = predictions[key] - truth[key]
        rows.append(
            {
                "image_id": key,
                "ground_truth": truth[key],
                "predicted": predictions[key],
                "signed_error": error,
                "absolute_error": abs(error),
            }
        )
    errors = [row["signed_error"] for row in rows]
    return {
        "images": len(rows),
        "mae": fmean(abs(e) for e in errors),
        "rmse": math.sqrt(fmean(e**2 for e in errors)),
        "bias": fmean(errors),
        "underestimated": sum(e < 0 for e in errors),
        "overestimated": sum(e > 0 for e in errors),
        "exact_accuracy": sum(e == 0 for e in errors) / len(errors),
    }, rows
