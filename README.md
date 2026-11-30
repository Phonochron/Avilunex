# Avilunex

Computer Vision for Intelligent Poultry Monitoring. Phase 0 establishes the project foundation; no detection model or application is implemented yet.

Planned capabilities: chicken detection, visible flock counting, spatial density mapping, crowding indicators, video intelligence, and a model performance lab. Visible counts are not total population estimates; density and crowding are not validated welfare measurements.

## Setup

Use Python 3.11 and uv with `uv.lock`. On this machine, `uv sync --locked --no-cache` succeeded according to the local-terminal evidence supplied by the user. The default uv cache has previously reported a Windows access error; `--no-cache` avoids using it.

```powershell
uv sync --locked --no-cache
uv --no-cache run --locked --no-sync pytest -q
uv --no-cache run --locked --no-sync ruff check .
uv --no-cache run --locked --no-sync ruff format --check .
```

Project-local validation and commit status are documented in [the completion report](reports/phase_00_completion.md).

The Python package lives under `src/avilunex`; configuration, data, apps, artifacts and reports have separate locations. See [architecture](docs/ARCHITECTURE.md), [requirements](docs/PRD.md), and [roadmap](docs/ROADMAP.md). ChickenDet from ChickenVerse is the planned primary dataset. Phase 1 will establish dataset provenance and suitability before any training.
