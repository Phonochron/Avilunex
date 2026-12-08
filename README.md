# Avilunex

> **A local computer-vision prototype for poultry images and sampled video.**

[Local setup](#setup) · [API and model provisioning](#local-api) · [Dashboard](#local-dashboard) · [Selected model card](docs/SELECTED_MODEL_CARD.md)

Avilunex brings detection, visible-bird counts, image-space spatial analytics, and model diagnostics into a local dashboard. The selected YOLO11n model runs through ONNX Runtime on the default CPU backend.

**Scope:** Public inference is not enabled. Model weights and datasets are not included; rights and checksums must be verified before local inference. Counts represent visible birds, not a validated full-flock estimate. Density and crowding are image-space indicators, not welfare measurements.

**Stack:** Python · FastAPI · ONNX Runtime · Next.js

Avilunex 0.9.0 is a local portfolio and research application. The dashboard and API run on your own computer; public inference is not enabled. Historical verification records are retained in [reports](reports/).

Computer Vision for Intelligent Poultry Monitoring. Avilunex includes ChickenDet preparation, frozen YOLO11n inference, image and video analytics, and a local dashboard.

The dashboard brings together chicken detection, visible flock counting, spatial density, relative concentration, sampled video intelligence, and a model performance lab. Counts cover birds visible in the input. Density and crowding are image-space indicators without physical area calibration or welfare validation.

## Setup

Install Python 3.11 and uv, then use the locked dependencies to set up and validate the project:

```powershell
uv sync --locked --no-cache
uv --no-cache run --locked --no-sync pytest -q
uv --no-cache run --locked --no-sync ruff check .
uv --no-cache run --locked --no-sync ruff format --check .
```

The `--no-cache` option avoids cache permission issues in restricted environments. See the [Phase 0 report](reports/project_foundation.md) for validation evidence and limitations.

The Python package lives under `src/avilunex`; configuration, data, artifacts and reports have separate locations. See [architecture](docs/ARCHITECTURE.md), [requirements](docs/PRD.md), and [roadmap](docs/ROADMAP.md). See the [ChickenDet dataset card](docs/DATASET_CARD.md) for provenance, preparation and release limitations, and the [Phase 1 report](reports/dataset_engineering.md) for the readiness decision.

The YOLO11n baseline workflow, CUDA setup and reproduction commands are described in the [baseline model card](docs/BASELINE_MODEL_CARD.md). See the [Phase 2 report](reports/baseline_model_development.md) for measured progress.

Phase 3 selected YOLO11n at 640 pixels with confidence 0.45 and NMS IoU 0.50. Use [the selected model configuration](configs/experiments/selected_model.yaml) for downstream inference. See the [selected model card](docs/SELECTED_MODEL_CARD.md) and [Phase 3 report](reports/model_benchmarking_and_improvement.md) for the validation and held-out evidence.

For still images, install the locked training group and run the analysis CLI:

```powershell
uv sync --locked --no-cache --group training
uv --no-cache run --locked --no-sync python scripts/analyze_image.py --image PATH --output-dir artifacts/analytics/my_analysis --device cpu --visualize
```

See the [analytics specification](docs/ANALYTICS_SPEC.md), [Phase 4 report](reports/poultry_intelligence_engine.md), and [example notebook](notebooks/06_poultry_intelligence.ipynb).

For local video, sample frames into a time series and optionally export annotated MP4:

```powershell
uv --no-cache run --locked --no-sync python scripts/analyze_video.py --video PATH --output-dir artifacts/video/my_analysis --device cpu --preset standard --export sampled
```

See the [video specification](docs/VIDEO_INTELLIGENCE_SPEC.md) and [Phase 5 report](reports/video_intelligence.md).

Phase 5 passed real-video integration on three checksum-verified NESTLER recordings with CPU and CUDA. See the [verification results and provenance](reports/video/real_video_verification.md). Field counting accuracy remains unevaluated.

## Local API

The dataset, trained checkpoint, and ONNX weights are not included in this repository. A fresh clone cannot perform real inference until the model is independently provisioned with the required rights and its checksum verified. See [model provisioning](docs/MODEL_PROVISIONING.md) and [license compliance](docs/LICENSE_COMPLIANCE.md).

Install CPU ONNX and API dependencies with `uv --no-cache sync --locked --group api --group onnx-cpu`. To build the local ONNX artifact from the frozen checkpoint, add `--group training --group onnx-export` and run `scripts/export_onnx.py` with the project Python. Then start the API on loopback:

```powershell
uv --no-cache run --locked --no-sync python scripts/serve_api.py
```

The default CPU backend is ONNX and the default CUDA backend is PyTorch. See the [inference runtime](docs/INFERENCE_RUNTIME_SPEC.md), [API specification](docs/API_SPEC.md), and [Phase 6 report](reports/inference_optimization_and_api.md).

## Local dashboard

Keep the API running on port 8000. For playback of the sampled annotations in browsers, make FFmpeg with the `libvpx-vp9` encoder available on `PATH`, or set `AVILUNEX_FFMPEG` to its executable path before starting the API. The sampled MP4 remains available for download.

In a second terminal, use Node.js 22 or newer and npm.

```powershell
cd frontend
npm ci
Copy-Item .env.example .env.local
npm run dev
```

Open the dashboard at [http://127.0.0.1:3000](http://127.0.0.1:3000). Set `NEXT_PUBLIC_API_BASE_URL` in `.env.local` before building if your local FastAPI port differs. For a production-mode local check, run `npm run build` followed by `npm run start`.

See the [frontend specification](docs/FRONTEND_SPEC.md), [design system](docs/DESIGN_SYSTEM.md), and [Phase 7 report](reports/dashboard_development.md) for browser test setup and integration evidence.

See the [supported media guide](docs/SUPPORTED_MEDIA.md) for upload limits and the [system test plan](docs/SYSTEM_TEST_PLAN.md) for release checks. The supplied API launcher supports trusted loopback use. Public deployment remains blocked pending the [release checklist](docs/RELEASE_CHECKLIST.md).
