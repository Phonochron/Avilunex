# Test plan

| Phase | Checks | Exit evidence |
| --- | --- | --- |
| Foundation | Import package, parse TOML and YAML, check environment diagnostics and Ruff, verify Git ignore rules for data, weights, runs and credentials. | Record commands, interpreter, outputs and blockers. |
| Dataset readiness | Match image-label pairs, validate boxes and class IDs, inspect annotation samples, check exact and near-duplicate leakage, check group disjointness and independent test provenance. | Versioned inventory and split manifests, quality report and explicit licensing status. |
| Baseline and benchmark | Validate metric calculations on synthetic cases, including zero ground truth, overcounting and cap saturation. Reproduce resolved configuration and verify test exclusion from tuning. | Run metadata, held-out metrics, timing settings and failure examples after selection is frozen. |
| Application MVP | Check valid and invalid uploads, size limits, box alignment, confidence boundaries, zero detections, grid edge assignments and totals. Exercise the full upload-to-results flow. | API and UI tests plus measured latency on the intended device. |

Use synthetic fixtures for logic tests. Use approved local data for benchmarks and retain media according to the recorded policy.
