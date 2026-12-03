# Production CPU runtime

The Phase 9A serving profile uses Python 3.11, NumPy, Pillow, OpenCV headless, ONNX Runtime CPU, FastAPI, Uvicorn, Pydantic, multipart parsing and Python's SQLite. Optional browser playback uses a verified operator-provided FFmpeg with VP9 encoding. OpenCV handles the normal sampled MP4 export.

```powershell
$env:UV_PROJECT_ENVIRONMENT = 'artifacts/api/production-env'
uv --no-cache sync --locked --no-default-groups --group production
uv --no-cache lock --check --offline
uv --no-cache run --no-sync python scripts/verify_model_provisioning.py --model PATH_TO_APPROVED_ONNX
```

Use a writable, dedicated storage root. Provision the model and its sidecar as described in [Model provisioning](MODEL_PROVISIONING.md). Build the dashboard with `NEXT_PUBLIC_API_BASE_URL=/` only for a same-origin gateway. Set `AVILUNEX_DEMO_ORIGIN` to the exact origin and inject `AVILUNEX_DEMO_CODE` separately through the operator's secret store. For controlled local validation, launch on loopback:

```powershell
uv --no-cache run --no-sync python scripts/serve_api.py --profile portfolio --model PATH_TO_APPROVED_ONNX --port 8077
```

`/health` reports process liveness. `/ready` returns 503 when model/session initialization failed. The listener uses one worker and ignores forwarded addresses. A future gateway must terminate HTTPS, preserve Origin, normalize the upstream Host to the private listener, enforce request time and size bounds, and bypass caching on private requests. Keep the backend inaccessible directly from the public network. Before hosted use, verify target-host decoder sandboxing, resource limits, retention, access-code distribution and rotation, logging, and shutdown behavior.

| Workflow | Dependencies and boundary |
| --- | --- |
| CPU serving, image analytics and video | `production`; no desktop OpenCV or export tooling |
| Trusted local API | `api` and `onnx-cpu`; default dev group optional |
| Training, detection evaluation and MLflow | `training`; use the checkpoint locally under the established provenance |
| Model export | `training` plus `onnx-export`; separate from serving |
| CUDA benchmarking | `onnx-cuda` for the optional candidate; PyTorch remains the existing CUDA choice |
| Notebooks and plotting | `dev` with the group needed for the specific notebook |
| Test client and process benchmarks | `api-test` and `benchmark` as needed |

Run `scripts/verify_production_runtime.py` with the same `--image` and `--video` against the trusted ONNX CPU environment first. Run it in the isolated environment with `--model` and `--reference` pointing to the baseline `verification.json`. Use distinct ignored `--output` directories. The script compares image detections, confidence and boxes, density raster, grid, concentration, video timestamps and temporal fields, timing-independent JSONL and CSV, and export readability. Repeat on the target OS if the decoder build differs. See the [recorded results](../reports/release/production_readiness.json).

For HTTP regression, use `scripts/benchmark_api.py --release-profile local|portfolio --port PORT --pid PID --image IMAGE --video VIDEO --output NEW_JSON_PATH`. Use a fresh service for each run so hourly quotas start empty. The 10-request image workload fits a single session. The Phase 8 50-request P95 is historical and has a different sample size.

The Phase 9C.1B browser companion uses a local-file protocol allowlist, the MP4 demuxer, and the first video stream. This control applies to the generated MP4-to-WebM conversion. Uploaded image and video decoders still require an OS-isolated worker before hosting. See the [secure runtime report](../reports/secure_inference_runtime.md) for the blocked Linux security gate.
