"""Score complete validation results with the predeclared Phase 3 rubric."""

import math


def score(metrics: dict[str, float], rubric: dict) -> dict[str, float]:
    """Return component scores and their weighted total."""
    scales = rubric["normalization"]["scales"]
    result = {}
    for criterion, rule in rubric["criteria"].items():
        component = 0.0
        for name, weight in rule["metrics"].items():
            value = metrics.get(name)
            if value is None or not math.isfinite(value):
                raise ValueError(f"Missing or nonfinite metric: {name}")
            if name in scales:
                if name.endswith("_increase"):
                    value = max(0.0, value)
                if value < 0:
                    raise ValueError(f"Negative metric: {name}")
                normalized = 1 / (1 + value / scales[name])
            else:
                if not 0 <= value <= 1:
                    raise ValueError(f"Metric must be in [0, 1]: {name}")
                normalized = value
            component += weight * normalized
        result[criterion] = component
    result["total"] = sum(rule["weight"] * result[key] for key, rule in rubric["criteria"].items())
    return result


def eligible(metrics: dict[str, float], baseline: dict[str, float], rubric: dict) -> bool:
    """Check required validation guardrails before comparing scores."""
    limits = rubric["eligibility"]
    keys = ("map50_95", "fixed_point_f1", "dense_mae")
    if any(
        item.get(key) is None or not math.isfinite(item[key])
        for item in (metrics, baseline)
        for key in keys
    ):
        return False
    try:
        score(metrics, rubric)
    except ValueError:
        return False
    return (
        metrics["map50_95"]
        >= baseline["map50_95"] * limits["minimum_map50_95_relative_to_baseline"]
        and metrics["fixed_point_f1"]
        >= baseline["fixed_point_f1"] - limits["maximum_fixed_point_f1_drop"]
        and metrics["dense_mae"] <= baseline["dense_mae"] + limits["maximum_dense_mae_increase"]
    )
