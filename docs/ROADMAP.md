# Roadmap

All phases after Phase 0 require separate authorization. Deliverables and gates are planned.

## Project Foundation
- Objective: Establish scope and reproducible environment.
- Dependencies: None.
- Deliverables: Documentation, tooling and hardware report.
- Quality gate: Checks pass and blockers resolved.

## Dataset Engineering
- Objective: Validate provenance and construct leakage-resistant splits.
- Dependencies: Phase 0.
- Deliverables: Dataset card, manifests and audit.
- Quality gate: Rights, integrity, grouping and split checks reviewed.

## Baseline Model Development
- Objective: Train a reproducible baseline.
- Dependencies: Phase 1.
- Deliverables: Config, trained artifact and validation report.
- Quality gate: Reproducible run and documented baseline; verify PyTorch CUDA runtime in the actual training environment before GPU training.

## Model Benchmarking & Improvement
- Objective: Compare candidates fairly.
- Dependencies: Phase 2.
- Deliverables: Benchmark and error analysis.
- Quality gate: Same data and evaluation protocol; test protected.

## Poultry Intelligence Engine
- Objective: Create visible-count and spatial summaries.
- Dependencies: Phase 3 frozen model and operating point.
- Deliverables: Still image detector, analytics modules, CLI, and validation notebook. See [Phase 4 evidence](../reports/poultry_intelligence_engine.md).
- Quality gate: Correctness and limitations reviewed.

## Video Intelligence
- Objective: Analyze sampled frames with timestamps.
- Dependencies: Phase 4.
- Deliverables: Offline sampled video pipeline, CLI, verified MP4 export and structured time series. See [Phase 5 evidence](../reports/video_intelligence.md).
- Quality gate: Frame sampling, failures and performance checked.

## Inference Optimization & API
- Objective: Expose versioned inference and assess optimization.
- Dependencies: Phases 2 and 4.
- Deliverables: API and export evaluation.
- Quality gate: Contract, accuracy and latency checks pass.
- Completion evidence: [Phase 6 report](../reports/inference_optimization_and_api.md) and [OpenAPI contract](openapi.json).

## Dashboard Development
- Objective: Present analysis and evaluation.
- Dependencies: Phase 6.
- Deliverables: Local dashboard for image, video, spatial, benchmark, and service workflows.
- Quality gate: Real browser integration and playback, usability, accessibility, and regression checks.
- Evidence: [Frontend report](../reports/dashboard_development.md).

## System Integration & Testing
- Objective: Verify complete workflows.
- Dependencies: Phases 5, 6 and 7.
- Deliverables: Integration tests and operational report.
- Quality gate: End-to-end quality and security gates pass.
- Status: PASS for trusted local CPU use in 0.9.0. Public deployment remains blocked. [Phase 8 system verification](../reports/system_integration_and_release_hardening.md).

## Deployment & Portfolio
- Objective: Prepare authorized deployment and truthful evidence.
- Dependencies: Phase 8.
- Deliverables: Deployment documentation and portfolio.
- Quality gate: Approval, operational checks and evidence review.
- Phase 9A records production CPU and protected demo evidence. Public inference authorization is unresolved, and public deployment remains a separate decision. [Phase 9A report](../reports/production_readiness.md)

## Accelerated MVP path
After approval, proceed 1 ? 2 ? 4 ? 6 ? 7 ? targeted integration from 8. Defer Phase 3 advanced benchmarking and Phase 5 video; retain a held-out baseline evaluation and explicit limitations. Deployment remains a separate authorized decision.
