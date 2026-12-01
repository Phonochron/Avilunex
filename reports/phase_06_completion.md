# Phase 6 — Inference optimization and local API

**Quality gate: PASS.** The CPU ONNX candidate passed every predeclared validation gate. PyTorch remains the default for CUDA. Avilunex 0.7.0 provides a local FastAPI interface for image analysis and bounded, asynchronous video jobs.

## Frozen export and providers

The export used the Phase 3 checkpoint SHA-256 `73ede7bc2c4aca8aa333985737db81072524564637a038d6677826546cfc4359`. ONNX checker and a CPU inference verified the 10,564,890-byte model. Its SHA-256 is `b1634d812acd9a4a179b24373b39845658726d6e312633171bc64da8f9cc071e`. The graph is opset 17, FP32, static batch one, with input `images [1,3,640,640]` and output `output0 [1,5,8400]`, no embedded NMS and no simplification. Export took 3.869 s before the runtime smoke. Versions: Python 3.11.9, Ultralytics 8.3.235, PyTorch 2.9.1+cu128, ONNX 1.20.1 and ONNX Runtime 1.23.2.

ONNX CPU used CPUExecutionProvider and the full image path ran without importing PyTorch or Ultralytics. A separate mutually exclusive GPU wheel profile initialized CUDAExecutionProvider and showed 478 CUDA node execution events across the profiled runs, with no CPU node events observed. CUDA libraries were preloaded from the existing PyTorch environment. A missing `nvrtc64_120_0.dll` warning did not block real inference or benchmarking. ONNX CUDA has no separate full validation parity result, so PyTorch CUDA remains the default GPU profile.

## Validation parity

The square 640 input, class 0 Chicken and operating point (confidence 0.45, NMS IoU 0.50, max_det 150) were frozen before evaluation. On 24 deterministic validation samples, max normalized input difference was 5.96e-8 and max raw output difference was 2.05 across mixed box and score channels. Raw box channels use pixel units. On all 1,067 validation images, count agreement was 99.44%, mean absolute count delta 0.005623 and mean matched box IoU 0.999877. There were five unmatched PyTorch boxes and one unmatched ONNX box (minimum matched IoU 0.922491 and maximum matched score difference 0.002284). All class IDs and accepted detections were valid, and all grids conserved counts. Exact grids and concentration matched on 1,061 images; density arrays matched on 1,043.

| Validation measure | PyTorch CUDA reference | ONNX CPU |
| --- | ---: | ---: |
| Standard AP50 | 0.988338 | 0.988341 |
| Standard AP50–95 | 0.899763 | 0.899779 |
| Fixed-point precision | 0.967754 | 0.967909 |
| Fixed-point recall | 0.969938 | 0.969938 |
| Fixed-point F1 | 0.968844 | 0.968922 |
| Counting MAE | 0.800375 | 0.802249 |
| Counting RMSE | 1.201374 | 1.202933 |
| Signed counting bias | +0.052484 | +0.048735 |

Operational metrics use the original annotation counts. Standard AP uses a separate threshold and the validator's duplicate removal (one box of 24,815). The held-out split did not enter runtime selection. Exact thresholds, discrepant image IDs and full precision metrics are in [parity results](optimization/parity_results.json).

## Runtime measurements

Ryzen 7 7435HS, RTX 4060 Laptop with 8,188 MiB VRAM, driver 591.66, 11.69 GiB RAM. Same 24 validation images, two measured passes, eight warmups, four CPU threads, batch one and visualization off. Cold load includes verification and first use. RSS is sampled per process. PyTorch stage timing is synchronized by its inference profiling path, and ONNX model timing includes transfers to and from its provider.

| Profile | Cold load (s) | Image P50 (ms) | Image P95 (ms) | Model P50 (ms) | Sampled peak RSS (MiB) |
| --- | ---: | ---: | ---: | ---: | ---: |
| PyTorch CPU | 3.55 | 98.61 | 127.71 | 69.46 | 657.2 |
| PyTorch CUDA | 3.00 | 53.53 | 69.13 | 12.84 | 1,178.7 |
| ONNX CPU | 0.25 | 60.51 | 93.14 | 38.69 | 182.2 |
| ONNX CUDA | 1.25 | 27.51 | 37.40 | 7.81 | 851.2 |

ONNX CPU cut median end-to-end latency by 38.6% and sampled peak RSS by 72.3% versus PyTorch CPU. Choose it for CPU on that measured evidence. The ONNX file is larger than the checkpoint. [Stage timings, throughput, file size and memory](optimization/runtime_benchmark.csv) · [Runtime decision](optimization/runtime_selection.json)

The four profiles each processed the three verified NESTLER derivatives using 2 FPS and sampled box export. Every run decoded the complete source and reopened its respective 140, 61 or 81 output frames. Elapsed seconds include rendering, encoding and reopening the export.

| Profile | Clip 1 s / RTF | Clip 2 s / RTF | Clip 3 s / RTF |
| --- | --- | --- | --- |
| PyTorch CPU | 12.86 / 0.185 | 13.74 / 0.454 | 10.58 / 0.263 |
| PyTorch CUDA | 6.08 / 0.087 | 11.26 / 0.372 | 6.99 / 0.174 |
| ONNX CPU | 8.35 / 0.120 | 10.74 / 0.355 | 8.62 / 0.215 |
| ONNX CUDA | 3.89 / 0.056 | 10.10 / 0.333 | 6.73 / 0.167 |

See [video benchmarks](optimization/runtime_video_benchmark.csv) for decode, inference, analytics, encoding, writing, RSS, and measurable PyTorch GPU memory. ONNX GPU allocator peaks were unavailable. Full-rate performance and field counting accuracy are not established by these results.

## API verification and Phase 7 handoff

An actual loopback Uvicorn process served health, readiness, model data and OpenAPI. A validation image returned 35 visible detections with grid total 35, and its JPEG artifact was retrieved. Five warm image trials measured 120.98 ms median over HTTP versus 64.58 ms direct (56.40 ms difference including transport, validation, persistence and response). A real NESTLER submission returned 202, reached SUCCEEDED in 13.16 s, decoded 603 source frames and exported 61 sampled frames. Its downloaded MP4 reopened and decoded all 61 frames. [HTTP evidence](optimization/api_integration.json)

Automated API checks cover queue overflow, queued and running cancellation, restart handling, partial and failed work, recovery after inference failure, request and decoded dimension limits, storage quota, unsafe artifact paths, and CORS. The [executed notebook](../notebooks/08_inference_optimization.ipynb) plots the measured image results and summarizes the video runs. The [API specification](../docs/API_SPEC.md) lists the endpoints and startup command, with a checked-in [OpenAPI contract](../docs/openapi.json) for Phase 7.

Final verification: locked synchronization, 83 pytest tests, Ruff lint, Ruff format (119 files), offline lock check (168 packages), Avilunex 0.7.0 import, frozen checkpoint checksum and Git diff checks passed. Starlette reported one compatibility deprecation warning for its HTTPX test client.

Job state and artifacts live on local disk. Requests are intended for a trusted local machine. Video timings measure 2 FPS sampled analytics, and the reference scientific limitations from Phase 5 still apply. Model weights, uploaded media and generated artifacts remain local.
