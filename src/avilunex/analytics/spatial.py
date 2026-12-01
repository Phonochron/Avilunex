"""Image-space grids with zero-based row and column indices."""

from avilunex.analytics.schemas import Detection


def cell(x: float, y: float, width: int, height: int, rows: int, columns: int) -> tuple[int, int]:
    return min(rows - 1, int(y / height * rows)), min(columns - 1, int(x / width * columns))


def grid(detections: list[Detection], width: int, height: int, rows: int, columns: int) -> dict:
    counts = [[0] * columns for _ in range(rows)]
    for item in detections:
        row, column = cell(*item.center, width, height, rows, columns)
        counts[row][column] += 1
    total = sum(map(sum, counts))
    peak = max(map(max, counts))
    occupied = sum(value > 0 for row in counts for value in row)
    return {
        "rows": rows,
        "columns": columns,
        "counts": counts,
        "total": total,
        "x_edges": [i / columns for i in range(columns + 1)],
        "y_edges": [i / rows for i in range(rows + 1)],
        "occupied_zones": occupied,
        "occupied_ratio": occupied / (rows * columns),
        "peak_count": peak,
        "peak_share": peak / total if total else 0.0,
        "peak_zones": [
            [r, c]
            for r, row in enumerate(counts)
            for c, value in enumerate(row)
            if peak and value == peak
        ],
    }
