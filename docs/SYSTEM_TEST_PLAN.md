# System test plan

Start from a clean Windows workspace with Python 3.11, uv, npm, the frozen checkpoint and its ONNX export. Install the API, ONNX CPU, API test, and benchmark groups with the lockfile. Point `AVILUNEX_FFMPEG` at a local executable with VP9 support. Start the API on loopback with a separate ignored artifact directory. Supply a ChickenDet validation still and an authorized NESTLER remux through `AVILUNEX_E2E_IMAGE` and `AVILUNEX_E2E_VIDEO`. Set `NEXT_PUBLIC_API_BASE_URL` before building so the browser and tests use the same origin.

```powershell
.venv/Scripts/python.exe scripts/run_system_checks.py --browser
.venv/Scripts/python.exe scripts/benchmark_api.py --port 8000 --image PATH --video PATH --pid PID --output PATH
```

Playwright uses `PLAYWRIGHT_CHANNEL` to select Edge, Chrome, or Playwright Firefox. Use an available install and name the browser used. Inspect the seven routes at 1440 × 900, 1280 × 800, 768 × 1024, and 390 × 844. Check the real upload, polling, recovery after reload, result rendering, seek, and download workflows. Exercise simulated offline and job failures separately from real inference. Save private traces and screenshots under ignored directories.

The [frozen workload](../configs/testing/system_test.yaml) defines loopback health probes, 50 sequential image requests, and concurrency up to four. The benchmark records HTTP latency for successful requests and separates expected overload responses. One short video measurement includes upload, queue, service, and polling. Sampled RSS is a lower bound on peak usage. The workload budgets are 100 ms for idle health P95 and 500 ms for a representative image HTTP request. A single image trial cannot establish a statistically useful P95.

Track near-limit video, mixed load, sustained soak, and process restarts separately. Stop bounded local tests if the host approaches disk or memory capacity. Preserve fixture provenance and report skipped, blocked, and failed cases separately. See the [Phase 8 report](../reports/system_integration_and_release_hardening.md).

Use `--soak` for the configured 15-minute run. It sends one image request at a time with a ten-second pause and stops if available physical memory falls below 1 GiB or free disk falls below 2 GiB. Set `--output` to a fresh file in an ignored directory during testing.

Provision the authorized checkpoint at the selected-model config path. Place the matching ONNX file and adjacent JSON export manifest at the runtime config path, then run `scripts/verify_release.py`. The repository's export procedure is `scripts/export_onnx.py` in a separate environment. Review the export dependency advisories before selecting that environment. [Runtime specification](INFERENCE_RUNTIME_SPEC.md)
