# Poultry Intelligence Engine

**Quality gate: PASS.** Avilunex 0.5.0 provides still image inference and analytics through a reusable engine, CLI and executed notebook.

## Frozen inputs and consistency

The engine loaded the Phase 3 selection unchanged: YOLO11n 640, FP32, square letterbox, confidence 0.45, NMS IoU 0.50, max_det 150, class 0 Chicken. Checkpoint SHA-256: `73ede7bc2c4aca8aa333985737db81072524564637a038d6677826546cfc4359`. ChickenDet manifest SHA-256: `049bb5c70414ad36cd8e3affcb24b7371e23c48f0f8b5342cf3a400cf52e31c9`.

The notebook sampled eight validation images from each of three count strata with seed 42. Stratum boundaries were training count tertiles. All 24 images contained at least one pair of intersecting detection boxes on both devices. Each device matched all 24 archived Phase 3 counts exactly (MAE/RMSE/bias 0). Against original annotations, the sample MAE was 0.75, RMSE 1.040833 and signed bias +0.25 on both devices. This small sample verifies integration; Phase 3 accuracy remains the evaluation reference. All 48 device/image cases matched retained detections, visible count, grid sum and density mass within 1e-9. The held-out split was not used.

## Performance

24 images per device after three warmups, batch one, four PyTorch CPU threads, FP32, CUDA synchronized. Total includes decoding and all four requested visualizations and excludes disk writes. GPU: RTX 4060 Laptop. Exact stage values and counts are in the [integration report](analytics/integration_report.json).

| Stage | CPU P50 (ms) | CUDA P50 (ms) |
| --- | ---: | ---: |
| Decode | 18.168 | 16.033 |
| Inference | 79.125 | 36.076 |
| Detection adaptation | 0.135 | 0.192 |
| Counting | 0.010 | 0.008 |
| Grid and concentration | 0.048 | 0.039 |
| Density | 1.644 | 1.446 |
| Visualization | 49.180 | 43.412 |
| Total | 156.782 | 107.672 |
| Total P95 | 223.543 | 134.259 |

Stage percentiles are measured independently and need not add up. The density and concentration equations, grid indexing, and limitations are documented in the [analytics specification](../docs/ANALYTICS_SPEC.md). The local sample in `artifacts/analytics/sample_analysis/` contains the full result and overlays. A short excerpt:

```json
{
  "schema_version": "1.0",
  "status": "OK",
  "counting": {"visible_count": 33, "possible_truncation": false},
  "grid": {"rows": 4, "columns": 4, "total": 33},
  "concentration": {"index": 0.04009794918885829, "status": "OK"}
}
```

## Checks and handoff

- Project-local package import reported 0.5.0. The offline uv lock check resolved 158 locked packages. Only the project version changed in the lockfile.
- Full pytest: 43 passed. Ruff lint passed and 66 files passed the formatting check.
- Notebook execution succeeded on CPU and CUDA. A separate CLI run on each device produced count 32, matching the archived count, and wrote JSON, overlays and raw density. Sample imagery and weights were excluded from Git.
- Phase 5 can reuse the still image engine and frozen model. It will need an explicit frame sampling policy, timestamp and failure handling, and measurements on video. Detection errors propagate to counts and concentration. These image-space outputs do not establish population, physical density, or animal welfare.
