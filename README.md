# Avilunex

Computer Vision for Intelligent Poultry Monitoring. Version 0.4.0 includes ChickenDet preparation, baseline training, and benchmarked chicken detection and visible counting. The analytics and application are planned.

Planned capabilities: chicken detection, visible flock counting, spatial density mapping, crowding indicators, video intelligence, and a model performance lab. Visible counts are not total population estimates; density and crowding are not validated welfare measurements.

## Setup

Install Python 3.11 and uv, then use the locked dependencies to set up and validate the project:

```powershell
uv sync --locked --no-cache
uv --no-cache run --locked --no-sync pytest -q
uv --no-cache run --locked --no-sync ruff check .
uv --no-cache run --locked --no-sync ruff format --check .
```

The `--no-cache` option avoids cache permission issues in restricted environments. See the [Phase 0 report](reports/phase_00_completion.md) for validation evidence and limitations.

The Python package lives under `src/avilunex`; configuration, data, apps, artifacts and reports have separate locations. See [architecture](docs/ARCHITECTURE.md), [requirements](docs/PRD.md), and [roadmap](docs/ROADMAP.md). See the [ChickenDet dataset card](docs/DATASET_CARD.md) for provenance, preparation and release limitations, and the [Phase 1 report](reports/phase_01_completion.md) for the readiness decision.

The YOLO11n baseline workflow, CUDA setup and reproduction commands are described in the [baseline model card](docs/BASELINE_MODEL_CARD.md). See the [Phase 2 report](reports/phase_02_completion.md) for measured progress.

Phase 3 selected YOLO11n at 640 pixels with confidence 0.45 and NMS IoU 0.50. Use [the selected model configuration](configs/experiments/selected_model.yaml) for downstream inference. See the [selected model card](docs/SELECTED_MODEL_CARD.md) and [Phase 3 report](reports/phase_03_completion.md) for the validation and held-out evidence.
