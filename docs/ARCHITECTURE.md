# Architecture

This is a planned modular monorepo, not a deployed system. Components are introduced only in their authorized phase.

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

Inference will accept validated media and a versioned model, producing detections with confidence and coordinates. Analytics consumes these detections and reports visible counts and explained spatial proxies; video adds timestamps and sampling metadata. A future API exposes versioned contracts and a dashboard renders results and limitations. Boundaries must be specified and tested when implemented.

```mermaid
flowchart LR
  Config[Configs] --> Training[training]
  Data[data] --> Training
  Training --> Evaluation[evaluation]
  Evaluation --> Inference[inference]
  Inference --> Analytics[analytics]
  Video[video] --> Inference
  Analytics --> API[apps/api]
  API --> Dashboard[apps/dashboard]
```

## Responsibilities and decisions
`data` handles dataset validation and manifests; `models` defines candidate adapters; `training` orchestrates runs; `evaluation` implements frozen protocols; `inference`, `analytics` and `video` handle their respective outputs. `configs` describes runs; `artifacts` stores local outputs; `reports` documents evidence. YOLO and RT-DETR are candidates, not selections. A Python src-layout monorepo limits infrastructure overhead; heavy ML packages, API and frontend dependencies are deferred. Future deployment may use containerized API and dashboard with separately managed artifact storage, after security, operational and performance requirements are established.

## Dependency decision
Use uv with `uv.lock` and Python 3.11 for the project-local environment. The lock is consistent with `pyproject.toml`. The user reported a successful no-cache sync, and project-local import, tests and lint passed on review. The earlier Conda specification was only a fallback proposal.
