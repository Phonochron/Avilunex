# Avilunex

Computer Vision for Intelligent Poultry Monitoring. The project includes ChickenDet preparation, benchmarked chicken detection, and still image analytics for visible counts, spatial grids, relative density, and concentration.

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

For still images, install the locked training group and run the analysis CLI:

```powershell
uv sync --locked --no-cache --group training
uv --no-cache run --locked --no-sync python scripts/analyze_image.py --image PATH --output-dir artifacts/analytics/my_analysis --device cpu --visualize
```

See the [analytics specification](docs/ANALYTICS_SPEC.md), [Phase 4 report](reports/phase_04_completion.md), and [example notebook](notebooks/06_poultry_intelligence.ipynb).

For local video, sample frames into a time series and optionally export annotated MP4:

```powershell
uv --no-cache run --locked --no-sync python scripts/analyze_video.py --video PATH --output-dir artifacts/video/my_analysis --device cpu --preset standard --export sampled
```

See the [video specification](docs/VIDEO_INTELLIGENCE_SPEC.md) and [Phase 5 report](reports/phase_05_completion.md).

Phase 5 passed real-video integration on three checksum-verified NESTLER recordings with CPU and CUDA. See the [verification results and provenance](reports/video/real_video_verification.md). Field counting accuracy remains unevaluated.

## Local API

Install CPU ONNX and API dependencies with `uv --no-cache sync --locked --group api --group onnx-cpu`. To build the local ONNX artifact from the frozen checkpoint, add `--group training --group onnx-export` and run `scripts/export_onnx.py` with the project Python. Then start the API on loopback:

```powershell
uv --no-cache run --locked --no-sync python scripts/serve_api.py
```

The default CPU backend is ONNX and the default CUDA backend is PyTorch. See the [inference runtime](docs/INFERENCE_RUNTIME_SPEC.md), [API specification](docs/API_SPEC.md), and [Phase 6 report](reports/phase_06_completion.md).
