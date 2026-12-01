"""Sample-based temporal statistics and grid distribution changes."""

from collections import Counter, deque
from math import sqrt


def distribution_change(previous: dict, current: dict) -> float | None:
    if (
        (previous["rows"], previous["columns"]) != (current["rows"], current["columns"])
        or not previous["total"]
        or not current["total"]
    ):
        return None
    distance = 0.5 * sum(
        abs(a / previous["total"] - b / current["total"])
        for left, right in zip(previous["counts"], current["counts"], strict=True)
        for a, b in zip(left, right, strict=True)
    )
    return min(1.0, distance)


class Metric:
    def __init__(self) -> None:
        self.samples = 0
        self.total = 0.0
        self.peak = None
        self.timestamp = None

    def add(self, value: float | None, timestamp: float) -> None:
        if value is None:
            return
        self.samples += 1
        self.total += value
        if self.peak is None or value > self.peak:
            self.peak, self.timestamp = value, timestamp

    def summary(self) -> dict:
        return {
            "samples": self.samples,
            "mean": self.total / self.samples if self.samples else None,
            "maximum": self.peak,
            "peak_timestamp_seconds": self.timestamp,
        }


class Temporal:
    def __init__(self, window: int) -> None:
        self.counts: Counter[int] = Counter()
        self.recent: deque[int] = deque(maxlen=window)
        self.previous = None
        self.truncated = 0
        self.failed = 0
        self.count = Metric()
        self.change = Metric()
        self.sci = Metric()

    def add(self, result: dict, timestamp: float) -> dict:
        count = result["counting"]["visible_count"]
        grid = result["grid"]
        current_sci = result["concentration"]
        change = delta = count_change = None
        if self.previous is not None:
            last_time, last_count, last_grid = self.previous
            change = distribution_change(last_grid, grid)
            delta = timestamp - last_time
            count_change = count - last_count
        self.previous = timestamp, count, grid
        self.counts[count] += 1
        self.recent.append(count)
        self.count.add(count, timestamp)
        self.change.add(change, timestamp)
        if current_sci["status"] == "OK":
            self.sci.add(current_sci["index"], timestamp)
        self.truncated += result["counting"]["possible_truncation"]
        return {
            "rolling_count": sum(self.recent) / len(self.recent),
            "count_change": count_change,
            "distribution_change": change,
            "previous_valid_delta_seconds": delta,
        }

    def summary(self) -> dict:
        n = self.count.samples
        median = deviation = None
        if n:
            cumulative = 0
            middle = [(n - 1) // 2, n // 2]
            values = []
            for value, count in sorted(self.counts.items()):
                cumulative += count
                while middle and middle[0] < cumulative:
                    values.append(value)
                    middle.pop(0)
            median = sum(values) / 2
            mean = self.count.total / n
            deviation = sqrt(sum((key - mean) ** 2 * c for key, c in self.counts.items()) / n)
        return {
            "counting": {
                **self.count.summary(),
                "minimum": min(self.counts, default=None),
                "median": median,
                "population_stddev": deviation,
                "truncation_frames": self.truncated,
                "failed_frames": self.failed,
            },
            "distribution_change": self.change.summary(),
            "concentration": self.sci.summary(),
        }
