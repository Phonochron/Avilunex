# Roadmap

| Phase | Scope | Exit gate |
| --- | --- | --- |
| 0 ? Foundation | Product, architecture, dataset notes, experiment protocol, tooling and repository safety. | Required files reviewed, environment and checks recorded, unresolved assumptions explicit. |
| 1 ? Dataset readiness | Verify provenance and usage terms, inspect annotations, resolve leakage, define train and validation groups and reserve an independent test set. | Documented usage basis, versioned split manifests, quality report and protected test set. |
| 2 ? Baselines and benchmarking | Train candidate models, select model and thresholds on validation, then run frozen test evaluation. | Reproducible manifests, metrics, latency, failure cases and selected artifact. |
| 3 ? Application MVP | Implement Detection Studio, Spatial Intelligence and Model Intelligence Lab. | Upload-to-results checks and product acceptance evidence. |

Phase 1 begins only after explicit approval. Before starting, have Python 3.11 with the foundation tools working, access to the supplied local data, a source metadata and licensing review path, and a plan for obtaining capture groups and test annotations. Licensing, group leakage, and independent test eligibility must be resolved before training or making final benchmark claims.
