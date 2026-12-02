# Phase 8 · System integration and release hardening

**Phase gate: PASS for trusted local CPU. Public deployment: BLOCKED. Release version: 0.9.0.**

The starting Git commit was `a6c4eeda91594709c708b111a7a2ef5146c3f826` on `main`. The local release commit is titled `test(system): harden Avilunex for release readiness`. One unrelated untracked file was present at the start and excluded from the release.

## Verification and reproducibility

- `.venv/Scripts/python.exe scripts/verify_release.py` verified both actual model hashes against the frozen configuration and export evidence, and verified version metadata in Python and npm. The ONNX CPU API used 4 inference threads. No training, tuning, or model export was required.
- `uv --no-cache lock --check --offline` passed. The first clean Python sync was refused by the network tunnel. The authorized fresh download with `uv --no-cache sync --locked --group api --group onnx-cpu --group api-test --group benchmark` installed 75 packages in an isolated environment. Runtime imports and artifact verification passed there. Private model acquisition on a clean machine remains unverified.
- Fresh npm installation with `npm ci --offline=false --no-audit --no-fund --fetch-retries=0` installed 451 packages using a new empty cache directory and the copied package manifests.
- `npm run typecheck`, `npm run lint`, `npm test`, and `npm run build` passed on the installed frontend tree. There were 7 unit passes, zero failures and zero skips. The production build included seven application routes.
- The initial existing Python suite had 83 passes. Intermediate runs had a hardware-report timeout and a Windows temporary-directory rename denial while verification tasks overlapped. The independent `.venv/Scripts/python.exe -m pytest -q --basetemp PATH` run had **96 passes**, zero failures and zero skips, including 13 new cases. Ruff lint and format checks passed.

## Browser, media and recovery

The first Edge run had six passes and one failure. Analysis finished but the pre-existing port 8000 server had no FFmpeg browser encoder configured. A dedicated loopback API on port 8078 with the verified VP9 encoder was used for subsequent browser tests, with the frontend explicitly built for that origin. Edge passed all seven tests, including a real ChickenDet validation image with 22 detections and grid total 22, and a NESTLER clip with 61 samples from 603 decoded frames. That test covered reload recovery, source-time seeking, WebM playback, and HTTP 206 artifact ranges.

Chrome and Playwright Firefox 159.0 also passed all seven tests each against the dedicated service. No real-media case was skipped in these three browser runs. The dashboard was rebuilt for the usual API port 8000 after testing. The live service rejected the original IMKH media with HTTP 415 and confirmed a running video cancellation as `CANCELLED`. The 88-sample remux verification is historical Phase 7 evidence. Synthetic failures and cancellation views remain distinct from real inference. The media probe verified successful HTTP responses, finite concentration when available, consistent detections and grid totals, and a valid zero result with null concentration. See [robustness results](system/robustness_results.json).

In a separate live restart test on port 8077, the API process was stopped while a video job was running and then started again using its existing SQLite store. The job became `FAILED` with `restart_interrupted`, and startup recovery removed the interrupted upload. A synthetic H.264 variable-frame-rate fixture with three frame intervals completed at end of stream with eight samples from 22 decoded frames.

Two targeted browser tests were rerun in each browser with `playwright test -g 'landing, application routes|recovers after reconnection'`. All six executions passed. They covered visible keyboard focus, sidebar collapse, reduced motion and recovery from a temporarily aborted health request. The outage was simulated while reconnecting to the real local service.

## Local performance

Hardware was AMD Ryzen 7 7435HS, 11.69 GiB RAM and RTX 4060 Laptop GPU (8,188 MiB VRAM) on Windows build 26300. The serving runtime was Python 3.11.9, ONNX Runtime 1.23.2 and OpenCV 5.1.0 on CPU. FFmpeg 9.0.2 with VP9 was located through the environment override. A separate FFprobe executable was not found on PATH or in the local FFmpeg fixture directory.

`scripts/benchmark_api.py` measured loopback requests against port 8000, using a ChickenDet validation image and the official NESTLER remux. The host was also running other verification tasks. These measurements describe that run.

| Scenario | Successful | Expected 503 | Successful P95 | Sampled peak RSS |
| --- | ---: | ---: | ---: | ---: |
| Idle health | 20 / 20 | 0 | 2.623 ms | 59.312 MiB |
| Single image | 1 / 1 | 0 | 2,834.661 ms | 114.684 MiB |
| Sequential images | 50 / 50 | 0 | 10,556.471 ms | 127.398 MiB |
| Two concurrent clients | 1 / 10 | 9 | 1,233.613 ms | 121.527 MiB |
| Four concurrent clients | 1 / 20 | 19 | 750.572 ms | 128.191 MiB |
| Short video | 1 / 1 | 0 | 32,278.924 ms | 367.367 MiB |

Normal workloads returned zero unexpected failures. Health met the proposed 100 ms budget. Image latency exceeded the proposed 500 ms budget on the contended host. The single-image and single-video rows are individual observations. Concurrent 503s reflect bounded backpressure and are excluded from success-latency calculations. The short video completed and the annotated MP4 returned a valid byte range. The host had approximately 16.2 GiB free on the project volume at a spot check. Sustained disk growth and leakage were not measured.

A separate mixed workload used a 115.013-second derivative made by repeating the authorized remux and stream-copying into an ignored MP4 benchmark fixture. The source recording was preserved. The near-limit job finished at end of stream with 230 samples from 2,290 decoded frames. The annotated artifact served HTTP 206 and occupied 49,133,634 bytes. All five image uploads while the video ran returned HTTP 200. Peak sampled process RSS was 379.227 MiB and CPU was 370.8% across cores. The measured video HTTP upload response took 8.187 s, and upload through result and artifact check took 134.328 s. The video engine reported 124.065 s. See the [timing breakdown](system/robustness_results.json).

Queue saturation was exercised with the deterministic bounded queue and cancellation test. The repeat on the isolated FFmpeg-enabled API recorded 242.738 ms P95 for 50 sequential image requests with no failures. The single image took 628.576 ms. The first soak attempt stopped after two successful requests when available RAM fell below the configured 1 GiB threshold. It did not establish sustained resource use.

The subsequent isolated run completed the 15-minute soak. All 87 requests succeeded. Soak P95 was 630.499 ms and peak sampled API RSS was 98.465 MiB. The isolated artifact store grew by 1,194,279 bytes across the benchmark and soak. On that run, the health P95 was 4.528 ms, the single image returned in 382.072 ms, and P95 for 50 sequential images was 370.427 ms. These measurements support local operation under the tested load. The HTTP protocol differs from historical model-runtime benchmarks, and the run cannot establish production capacity or prove absence of a leak.

## Security, rights and scientific integrity

The launcher now refuses deployment profile activation. The trusted local API retains its upload limits, queue, storage quota, fixed FFmpeg arguments, artifact checks, and sanitized errors. A single operating process and trusted local users remain requirements. Protected identity, per-job ownership and rate enforcement require an implementation before public use.

The locked CPU audit reported zero advisories across 79 packages. The export-inclusive audit reported 12 advisories on `onnx 1.20.1`. The server opens only its checksum-verified model with `onnxruntime`. Keep the exporter separate and evaluate fixed versions before distributing tooling. The npm audit reported zero findings. See the [security evidence](system/security_results.json).

The optional training and CUDA dependency audit reported four advisories on `torch 2.9.1+cu128`. The fresh CPU serving environment excludes that group. A compatible patched CUDA stack and parity evidence are prerequisites before release of that optional profile. [Advisory inventory](system/security_results.json)

Public inference and trained-weight redistribution require a rights decision that covers ChickenDet, Ultralytics, and the derived weights. The [license review](../docs/LICENSE_COMPLIANCE.md) records the source terms and remaining work.

The historical model card and lab retain validation and held-out labels, AP, MAE, signed bias, single-seed caveats, and runtime parity as agreement. Counts refer to visible detections per sampled frame. Field video accuracy, unique animal counts, physical density and welfare classification remain unevaluated. The [Phase 7 evidence](frontend/integration_report.json) records the prior UI and remux follow-up separately from the original 61-frame result.

The [system test plan](../docs/SYSTEM_TEST_PLAN.md), [test matrix](system/test_matrix.json), [performance CSV](system/performance_results.csv), [integration evidence](system/integration_results.json), and [release decision](system/release_readiness.json) document the outstanding checks.

## Replay commands

Run Python commands from the repository root. Use the fixture paths and isolated storage documented in the [system test plan](../docs/SYSTEM_TEST_PLAN.md).

```powershell
.venv/Scripts/python.exe scripts/verify_release.py
uv --no-cache lock --check --offline
.venv/Scripts/python.exe -m pytest -q --basetemp PATH
.venv/Scripts/python.exe -m ruff check .
.venv/Scripts/python.exe -m ruff format --check .
.venv/Scripts/python.exe scripts/serve_api.py --port 8078 --storage PATH
.venv/Scripts/python.exe scripts/benchmark_api.py --port 8078 --image PATH --pid PID --soak --output CSV
```

Run the frontend commands in `frontend/`. The test build and Playwright share the same explicit test API origin.

```powershell
$env:NEXT_PUBLIC_API_BASE_URL='http://127.0.0.1:8078'
npm run typecheck
npm run lint
npm test
npm run build
$env:PLAYWRIGHT_CHANNEL='msedge'
npm run e2e
```

Repeat with `PLAYWRIGHT_CHANNEL` set to `chrome` and `firefox`. Point both media environment variables at existing authorized fixtures before running the suite.
