# Avilunex

Computer Vision for Intelligent Poultry Monitoring. Phase 0 establishes the project foundation; no detection model or application is implemented yet.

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

The Python package lives under `src/avilunex`; configuration, data, apps, artifacts and reports have separate locations. See [architecture](docs/ARCHITECTURE.md), [requirements](docs/PRD.md), and [roadmap](docs/ROADMAP.md). ChickenDet from ChickenVerse is the planned primary dataset. Phase 1 will establish dataset provenance and suitability before any training.
