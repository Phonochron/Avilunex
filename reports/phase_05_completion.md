# Phase 5 completion

**Quality gate: PASS WITH DEFERRED REAL-VIDEO VERIFICATION.** Offline decoding, sampling, analytics, structured outputs and verified sampled MP4 export passed. No local genuine poultry recording with confirmed provenance and permission was available for this check.

## Inputs and consistency

- The Phase 4 engine reused YOLO11n at 640, FP32, confidence 0.45, NMS IoU 0.50, max_det 150, and class 0 Chicken. The frozen checkpoint SHA-256 was verified as `73ede7bc2c4aca8aa333985737db81072524564637a038d6677826546cfc4359`.
- The notebook built an MP4 from eight ChickenDet v1 validation stills (CC BY-NC-SA 4.0), each repeated across six frames. It contains artificial cuts. The encoded fixture SHA-256 was `f3ed0a52e7d6a4bef0916a8d919461b3608b902733ee7fffe329733c03df7010`. No held-out images were used.
- OpenCV decoded 48 frames at 640 × 480 and 12 FPS over four seconds. At 2 FPS it selected indices 0, 6, 12, 18, 24, 30, 36 and 42. Both CPU and CUDA matched the still image engine on all eight samples using losslessly saved copies of the decoded pixels. Counts equaled grid totals and density mass within 1e-9.
- The sampled MP4 reopened with all eight frames, the original dimensions and 2 FPS, with audio omitted. A separate bounded CUDA CLI run processed 13 decoded frames, selected and independently reopened three exported frames, and recorded `frame_limit`. The missing-input CLI check returned exit 1.

## Temporal and spatial results

The 2 FPS exported CPU run recorded visible counts `[32, 26, 31, 26, 29, 22, 10, 13]`, mean 23.625, median 26, population standard deviation 7.631145, and peak 32 at 0 seconds. There were no failed or potentially truncated samples. The seven available grid changes had mean TVD 0.433836 and maximum 0.572727 at 3 seconds. Across eight interpretable samples, mean SCI was 0.052816 and maximum 0.125333 at 3 seconds. These changes reflect the controlled still sequence, including artificial scene cuts.

## Performance

Same four-second fixture, three warmup frames per device, batch one, four PyTorch CPU threads, AMD Ryzen 7 7435HS and NVIDIA RTX 4060 Laptop. Export runs include grid rendering, encoding and redecoding the result. Values are single controlled runs. RTF is elapsed processing time divided by four seconds of source material.

| Device | Sampling | Mode | Samples | Elapsed (s) | Samples/s | RTF |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
| CPU | 2 FPS | Analytics | 8 | 0.8104 | 9.8717 | 0.2026 |
| CPU | 2 FPS | Export | 8 | 0.9702 | 8.2456 | 0.2426 |
| CPU | 5 FPS | Analytics | 20 | 1.8700 | 10.6951 | 0.4675 |
| CUDA | 2 FPS | Analytics | 8 | 0.3435 | 23.2894 | 0.0859 |
| CUDA | 2 FPS | Export | 8 | 0.4749 | 16.8462 | 0.1187 |
| CUDA | 5 FPS | Analytics | 20 | 0.8290 | 24.1253 | 0.2073 |

PyTorch CUDA peak allocated and reserved memory were 69,124,608 and 92,274,688 bytes. Peak host process memory was not measured. The [integration report](video/integration_report.json) contains exact stage times, decoder metadata, decoded throughput and export results. The pipeline streams frames and rows, retaining a bounded frame buffer, histogram over possible model counts, previous grid and bounded rolling window. Throughput at these sample rates does not establish full-frame live performance.

## Verification and handoff

- Project Python imported Avilunex 0.6.0 and verified the selected checkpoint. `uv --no-cache lock --check --offline` checked 158 packages.
- Project Python `-m pytest -q`: 65 passed. `-m ruff check .`, `-m ruff format --check .` (82 files), and `git diff --check` passed.
- [Notebook](../notebooks/07_video_intelligence.ipynb) execution completed. The sample summary, JSONL, CSV, annotated MP4 and keyframe overlays are local under `artifacts/video/sample_analysis/`.
- Phase 6 can consume the versioned outputs described in the [video specification](../docs/VIDEO_INTELLIGENCE_SPEC.md). Field validation still needs genuine footage with documented permissions and independent annotations. Visible counts describe each sampled frame; SCI and TVD do not establish welfare, unique animal counts or trajectories.
