# Offline video intelligence

From the repository root, install the locked training group and supply the local checkpoint in the Phase 3 selection. Phase 5 reuses the Phase 4 detector and its checkpoint checksum, class mapping, thresholds, and preprocessing.

```powershell
uv sync --locked --no-cache --group training
uv --no-cache run --locked --no-sync python scripts/analyze_video.py --video PATH --output-dir artifacts/video/my_analysis --device cuda --preset standard --export sampled --overlay grid
```

Use a new output directory. For CPU use `--device cpu`. For analytics without images use `--export none` (default). `--export sampled` supports boxes, grid, density, and an uncolored frame with the timestamp and count. `--max-frames` limits decoded inputs and `--max-seconds` bounds the source time from the first timestamp. Limits are recorded as intentional stops. A missing or corrupt input, unsupported codec, short read or runtime failure returns a nonzero CLI exit. A job with valid observations can retain partial rows and a `PARTIAL` summary. There is no resume protocol.

## Decoding and sampling

Sources are local files decoded incrementally with OpenCV. The tested container and codec are MP4 and MPEG-4 Part 2 (`mp4v`). Other inputs depend on installed decoders. The reported frame count and duration are estimates. A detectable short read is flagged when the decoder ends before the reported count; OpenCV cannot reliably distinguish all decoder failures from EOF when metadata is absent or incorrect. Video orientation is handled by the OpenCV backend; analysis uses decoded BGR pixels and dimensions. Invalid FPS requires an explicit `--fallback-fps`.

The first decoded frame anchors the clock. For a fixed rate, the sampler selects the first available frame at or beyond each time slot. If a gap spans several slots it selects the frame only once. Presets use 0.5, 2, 5 FPS and full frame. Decoder timestamps are used when finite and strictly increasing after the first frame. Repeated, invalid, or decreasing timestamps advance by one FPS interval and are marked estimated. A first invalid timestamp starts at zero. Exact VFR alignment is backend-dependent. Effective FPS uses successful samples divided by the observed analysis window (first to last traversed timestamp plus one nominal source frame interval).

## Per-frame and temporal outputs

- `video_summary.json` includes decoder metadata, the frozen model and analytics settings, sampling and stop status, sample statistics, warnings, performance and relative artifact references.
- `frame_analytics.jsonl` and `timeseries.csv` are written incrementally. Failed analyses have null counts. The JSONL includes grid counts, density metadata and concentration. Optional detections are controlled by the video config.
- Counts represent visible detections in each sample. Statistics are sample-based; standard deviation uses the population formula. The default rolling mean uses the five most recent successful samples, including the current sample. Failed observations are skipped; zero-count observations participate. Tied peaks use the earliest timestamp.
- Grid TVD is half the sum of absolute differences between normalized cell counts in consecutive valid frames. Incompatible and empty grids yield null, with the elapsed interval recorded. Concentration summaries include observations flagged `OK` by Phase 4. Density colors are independently normalized per image and do not measure absolute changes.

## Export and performance

Sampled MP4 contains only successful analyzed frames. It uses constant FPS set to the lower of requested and nominal source FPS, or source FPS for full-frame sampling. Timeline gaps and VFR are quantized; consult JSONL timestamps for source time. The encoder requires even dimensions and reopens the output to verify count, FPS and dimensions. Audio is omitted. Export uses the sampled frame's own boxes.

The engine retains the current frame, bounded visualization and map buffers, count histogram, last grid, and configurable rolling window. JSONL/CSV size grows with sample count. Timing separates decode, inference, analytics, rendering, encoding, row writing and export verification. RTF is total processing seconds divided by the estimated analyzed source duration. Sampling a video at 2 FPS does not establish full frame real-time throughput.

## Scope and provenance

The [notebook](../notebooks/07_video_intelligence.ipynb) builds a controlled MP4 from eight authorized local ChickenDet validation stills, runs CPU/CUDA comparisons, plots time series and saves selected overlays locally. It does not demonstrate genuine temporal motion. Independent poultry video and annotations are needed to validate field behavior and temporal count accuracy. The image-level Phase 3 MAE does not predict video accuracy.

The [real-video verification](../reports/video/real_video_verification.md) used three hen-house clips from the [verified NESTLER release](NESTLER_VIDEO_PROVENANCE.md). FFmpeg detected MPEG program streams with misleading frame count estimates behind MP4 filenames. A stream-copy remux preserved decoded pixels and timestamps and produced six complete CPU and CUDA analyses with readable exports. For similar inputs, independently audit the original stream and verify frame and timestamp equivalence before processing a derivative. Qualitative review found detections on equipment and missed birds in distant or obstructed views. Quantitative field accuracy remains unevaluated.

Camera motion, sparse sampling, detector errors, occlusion and max_det can affect counts and grid change. The pipeline does not estimate unique animals, behavior, physical density or welfare. Review [ChickenDet conditions](DATASET_CARD.md) and [Ultralytics terms](BASELINE_MODEL_CARD.md#license) before sharing footage, outputs or weights.
