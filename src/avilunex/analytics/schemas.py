"""Backend-independent detection records and analytics settings."""

import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Detection:
    class_id: int
    class_name: str
    confidence: float
    xyxy: tuple[float, float, float, float]
    center: tuple[float, float]
    width: float
    height: float


@dataclass(frozen=True)
class Settings:
    rows: int = 4
    columns: int = 4
    density_size: int = 256
    sigma_fraction: float = 0.04
    opacity: float = 0.45
    minimum_count: int = 10
    confidence_labels: bool = False

    def __post_init__(self) -> None:
        for value, low, high in (
            (self.rows, 1, 64),
            (self.columns, 1, 64),
            (self.density_size, 1, 1024),
            (self.minimum_count, 1, 10000),
        ):
            if type(value) is not int or not low <= value <= high:
                raise ValueError(f"Expected an integer in [{low}, {high}]")
        if self.rows * self.columns < 2:
            raise ValueError("Spatial concentration requires at least two grid cells")
        if not 0 < self.sigma_fraction <= 0.25 or not 0 <= self.opacity <= 1:
            raise ValueError("Invalid density sigma fraction or opacity")
        if type(self.confidence_labels) is not bool:
            raise ValueError("confidence_labels must be boolean")

    @classmethod
    def load(cls, path: Path) -> "Settings":
        return cls(**json.loads(path.read_text(encoding="utf-8")))
