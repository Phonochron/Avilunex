# Phase 5 completion

**Quality gate: PASS.** The official NESTLER archive was verified against the published checksum. Three representative videos were completely decoded on CPU and CUDA through verified MP4 remuxes, preserving all decoded pixels and timestamps. All six jobs ended `OK` and their exports reopened in full. See the [final verification report](video/real_video_verification.md) and [dataset provenance](../docs/NESTLER_VIDEO_PROVENANCE.md). Field counting accuracy remains **NOT EVALUATED**.

## Earlier local farm footage follow-up

Reference citation: NESTLER Horizon Project (Distributor). (2025, March 21). *NESTLER Poultry Video Dataset* (v1). Zenodo. [DOI 10.5281/zenodo.15063494](https://zenodo.org/records/15063494). The publisher describes fixed RGB cameras above poultry in a hen house (EU grant 101060762). The supplied dataset description specifies [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). It calls for attribution, a license link and disclosure of changes when sharing adapted footage. The license and release citation cannot independently authenticate the local copy.

The publisher lists an 82.0 MB archive with MD5 `edde39ceed6c6eb07afc27e17d50b79f`. The user-supplied `poultry_videos.zip` was 50,561,384 bytes, MD5 `c692b0c98ca263455c171e3a4b3793bc`, and contained eight MP4s rather than the 20 expected in the request. ZIP CRC checks passed. Extraction accepted only unique, allowlisted MP4 paths in the `videos/` directory, rejected symlinks and wrote into a new local destination with a bounded uncompressed size. No replacement footage was downloaded.

Three frames near 10%, 50% and 90% of the decodable sequence were visually reviewed for each clip. IDs below follow filename sort order. All eight opened as H.264; none reached its reported frame count. These discrepancies may reflect inaccurate container metadata or incomplete streams. OpenCV cannot determine the cause from the short read alone.

| Clip | Size | Source FPS | Reported frames | Decoded frames | Selected view |
| --- | --- | ---: | ---: | ---: | --- |
| 1 | 640 × 360 | 20 | 1,392 | 1,389 | Strong sun patches and shadows |
| 2 | 1920 × 1080 | 20 | 358,408 | 491 | |
| 3 | 1920 × 1080 | 25 | 757 | 603 | Wide overview with small birds around feeders |
| 4 | 1920 × 1080 | 30 | 537,465 | 392 | |
| 5 | 1280 × 720 | 20 | 486 | 485 | |
| 6 | 1280 × 720 | 30 | 1,206 | 804 | Closer oblique view with railing and partial occlusion |
| 7 | 1280 × 720 | 25 | 999 | 796 | |
| 8 | 1280 × 720 | 20 | 877 | 875 | |

The selected views were visually stable. Each was run with the frozen checkpoint at the default 2 FPS, with boxes and sampled MP4 export. Each job was correctly marked `PARTIAL` for the source short read. Across 564 analyzed rows (282 per device), JSONL and CSV agreed on indices, timestamps and visible counts. Indices and timestamps matched source sampling and increased strictly, with no fallback timestamps on these clips. All grid sums and density mass matched detection counts, and SCI/TVD values satisfied bounds and availability rules. All six MP4s reopened and decoded their full exported frame counts at 2 FPS. CPU and CUDA predicted the same count on 280 of 282 comparable timestamps. This is device agreement, with no ground-truth accuracy inference.

| Clip | Samples per device | CPU seconds / RTF / RSS MiB | CUDA seconds / RTF / RSS MiB |
| --- | ---: | --- | --- |
| 1 | 140 | 19.286 / 0.277 / 674 | 5.658 / 0.081 / 1,252 |
| 3 | 61 | 17.160 / 0.567 / 911 | 15.713 / 0.519 / 1,482 |
| 6 | 81 | 9.816 / 0.244 / 780 | 9.555 / 0.238 / 1,347 |

These single runs used four PyTorch CPU threads and three warmup inferences per device. Times include rendering, encoding and export verification. RTF uses the decodable time window. RSS is the whole process sampled every 50 ms, including loaded runtimes. Peak PyTorch CUDA memory was 69,124,096 bytes allocated and 92,274,688 bytes reserved on each clip. Source and prediction contact sheets, job JSON/JSONL/CSV and annotated MP4s are local in `artifacts/video/nestler_local_c692b0c9/`.

Review of three exported samples per clip showed repeated boxes on drinkers and pen structures in clip 1, while small distant birds were frequently unboxed in clip 3. Clip 6 showed false positives on equipment and missed visible birds beside the railing and in crowded areas. These observations indicate an operational domain shift. No verified frame annotations were available for error rates. The checkpoint and operating point were left frozen.

Follow-up checks passed: 65 tests, Ruff lint and format (83 files), offline lockfile verification (158 packages) and import at version 0.6.0.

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
- Phase 6 can consume the versioned outputs described in the [video specification](../docs/VIDEO_INTELLIGENCE_SPEC.md). Quantitative field counting evaluation still needs independent annotations. Visible counts describe each sampled frame; SCI and TVD do not establish welfare, unique animal counts or trajectories.
