# Avilunex ? Intelligent Poultry Monitoring System

Avilunex is an individual machine learning engineering portfolio project for precision poultry farming. Manual inspection of crowded broiler-house images takes time and can be inconsistent when animals overlap or lighting varies.

## Proposed MVP

- **Detection Studio** accepts one image, displays chicken bounding boxes and a visible count, and lets users adjust detection confidence.
- **Spatial Intelligence** displays image-grid counts and a heatmap based on the same filtered detections.
- **Model Intelligence Lab** presents reproducible benchmarks for detection quality, counting error, latency and failure cases.

Counts describe chickens visible in the image. The heatmap represents image-space distribution. Camera angle, occlusion and output limits can affect both. Video, tracking, live CCTV, animal health predictions, IoT and multi-farm management are outside the first release.

## Architecture and stack

The proposed modular monolith uses FastAPI for the application backend and React, TypeScript, Vite and Tailwind CSS for the frontend. Offline experiments use Python 3.11, Conda, PyTorch, Ultralytics YOLO, OpenCV, NumPy, Pandas and Jupyter. YAML, CSV and JSON capture experiment configuration and results. Pytest and Ruff check the Python foundation. Git tracks project source and approved summaries, with GitHub available for later publication. See the [architecture](docs/ARCHITECTURE.md) and [ML protocol](docs/ML_PROTOCOL.md).

## Dataset

PIO is the proposed primary dataset. License, release correspondence, annotation quality and split suitability require verification. See the [source record](https://doi.org/10.5281/zenodo.16686320) and [dataset card](docs/DATASET_CARD.md).

## Environment setup

From the repository root, create the Phase 0 Conda environment and run the checks.

```powershell
conda env create -f environment.yml
conda activate avilunex
python scripts/check_environment.py
python -m pytest
python -m ruff check .
```

The environment file declares only foundation tooling. Install the selected training and application dependencies in their respective phases. The optional environment template documents the future raw-data path.

## Status and reproduction

Phase 0 provides scope, architecture, dataset notes, experiment protocol and foundation checks. The commands above reproduce the foundation checks. Model benchmarks and application demonstrations will have their own reproduction instructions once executed. See the [roadmap](docs/ROADMAP.md) for phase gates and [decisions](docs/DECISIONS.md) for open issues.
