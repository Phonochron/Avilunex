# Architecture

Avilunex is a modular monorepo with a local API and dashboard. Production deployment is a later phase.

```mermaid
flowchart LR
  Raw[Source data and provenance] --> Prep[Validation and group-aware splits]
  Prep --> Train[Training and experiment records]
  Train --> Eval[Held-out evaluation]
  Eval --> Model[Approved model artifact]
  Input[Image or video] --> Infer[Inference]
  Model --> Infer
  Infer --> Analytics[Visible counts and spatial proxies]
  Analytics --> UI[API and dashboard]
```

## Lifecycle and boundaries
Dataset engineering will validate source rights, annotations and independent groups, then version immutable raw inputs and traceable derived splits. Training consumes explicit configuration and training/validation splits; evaluation reads a frozen model and untouched test split. Experiment records should include data versions, seeds, code revision, metrics and environment. Never choose a final architecture before evidence from a fair benchmark.

Phase 4 accepts validated still images and uses the frozen Phase 3 model to produce detections in original image coordinates. A backend-independent engine consumes those records and reports visible counts, spatial grids, relative density and concentration. See the [analytics contract](ANALYTICS_SPEC.md). Phase 5 feeds sampled decoded video frames into the same engine and streams a [timestamped time series](VIDEO_INTELLIGENCE_SPEC.md). Phase 6 exposes both workflows through a [local API](API_SPEC.md) and adds a validated [ONNX runtime](INFERENCE_RUNTIME_SPEC.md). Phase 7 adds a Next.js dashboard that consumes the versioned API and its artifacts. See the [frontend specification](FRONTEND_SPEC.md).

```mermaid
flowchart LR
  Config[Configs] --> Training[training]
  Data[data] --> Training
  Training --> Evaluation[evaluation]
  Evaluation --> Inference[inference]
  Inference --> Analytics[analytics]
  Video[video] --> Inference
  Analytics --> API[src/avilunex/api]
  API --> Dashboard[frontend]
```

## Responsibilities and decisions
`data` handles dataset validation and manifests. `models` defines candidate adapters, `training` orchestrates runs, and `evaluation` implements frozen protocols. `inference`, `analytics` and `video` own their outputs. `configs` describes runs, `artifacts` stores local outputs, and `reports` documents evidence. The frozen model is YOLO11n. Optional Python dependency groups separate training and inference profiles. The frontend has an independent npm lockfile. Future deployment requires infrastructure, security, and storage decisions.

## Dependency decision
Use uv with `uv.lock` and Python 3.11 for the project-local environment. The lock is consistent with `pyproject.toml`. The Phase 0 environment and development tools were also verified in a clean Windows installation. Conda is not the selected project environment manager.

Phase 9A adds a clean `production` dependency group for ONNX CPU serving and a [protected portfolio profile](DEMO_ACCESS_SPEC.md) with a private API listener, server-side sessions and job ownership in SQLite. The [runtime guide](PRODUCTION_RUNTIME.md) describes the local verification topology and the target-host requirements.
