"""Relative spatial concentration based on normalized squared cell shares."""


def concentration(grid: dict, minimum_count: int) -> dict:
    cells = grid["rows"] * grid["columns"]
    if cells < 2:
        raise ValueError("Spatial concentration requires at least two cells")
    total = grid["total"]
    index = None
    if total:
        h = sum((value / total) ** 2 for row in grid["counts"] for value in row)
        index = max(0.0, min(1.0, (h - 1 / cells) / (1 - 1 / cells)))
    return {
        "index": index,
        "status": "OK" if total >= minimum_count else "INSUFFICIENT_DATA",
        "minimum_count": minimum_count,
        **{
            key: grid[key]
            for key in ("rows", "columns", "peak_count", "peak_share", "occupied_ratio")
        },
    }
