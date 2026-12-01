# Phase 7 · Dashboard development

Quality gate **PASS**. Local release version **0.8.0**.

## Implementation

The local dashboard has seven routes for the landing page, overview, image analysis, video analysis, spatial inspection, model evidence, and service status. The TypeScript API layer uses the committed OpenAPI snapshot. It handles connection errors, refuses artifacts outside the trusted API origin, and stops video polling on terminal states. The workspace stores recent job references locally and supports dark and light themes. See the [frontend specification](../docs/FRONTEND_SPEC.md) and [design system](../docs/DESIGN_SYSTEM.md).

## Live browser verification

Microsoft Edge exercised the production Next.js build against FastAPI and the existing frozen ONNX CPU profile. The selected model was YOLO11n at 640 px, FP32, confidence 0.45, NMS IoU 0.50, and max detections 150. The frozen checkpoint and inference settings were retained.

- One local ChickenDet image returned 52 detections at 1280 × 720. Grid counts summed to 52. The browser switched overlays, rendered boxes only on the original local preview, reset zoom, downloaded the analysis JSON, and opened the spatial grid.
- A corrupted JPEG upload produced HTTP 422. Unsupported extensions were reported before submission. A simulated connection failure disabled submission and displayed an offline message.
- One local NESTLER recording entered the video queue with HTTP 202 and recovered by job ID after reload. It ended `SUCCEEDED` at 2 FPS with 61 samples from 603 decoded frames. The test checked increasing source timestamps, grid count conservation, and concentration values in [0, 1] where defined. The visible count ranged from 12 to 16. The analysis took 10.26 s with a real-time factor of 0.339. The job lasted 23.65 s from creation to completion, including optional WebM encoding.
- The browser loaded VP9 WebM metadata, played and advanced, then sought to a sample using its source timestamp and the sampled export time. The JSON summary, JSONL, CSV, original annotated MP4, and WebM responded to byte ranges with HTTP 206.
- The browser reused image and video results for spatial inspection. The Model Performance Lab read the historical Phase 2, 3, and 6 results through the benchmark endpoint. System Status used live health, readiness, and model metadata.
- Simulated partial, failed, and cancelled states covered the UI presentation. The genuine image and video workflows used the running inference service.

Source and rights details are recorded in the [ChickenDet dataset card](../docs/DATASET_CARD.md) and [NESTLER verification report](video/real_video_verification.md). The [integration evidence](frontend/integration_report.json) contains measured counts and timings without fixture media.

## Validation and visual review

| Command | Observed result |
| --- | --- |
| `npm ci --offline --no-audit --no-fund` in a clean directory with the committed manifests | Exit 0. Installed 451 packages from the local npm cache. |
| `npm run typecheck` | Exit 0. |
| `npm run lint` | Exit 0. |
| `npm test` | Exit 0. 7 unit tests passed. |
| `npm run build` | Exit 0. All 7 application routes generated. |
| `npm run e2e` with the local FastAPI service, Edge, and both media fixtures | Exit 0. 7 browser tests passed in 39.5 s with genuine-media cases enabled. |
| `uv --no-cache lock --check --offline` | Exit 0. |
| `.venv/Scripts/python.exe -c "import avilunex; print(avilunex.__version__)"` | Exit 0. Printed 0.8.0. |
| `.venv/Scripts/python.exe -m pytest -q` | Exit 0. 83 tests passed in 13.27 s with the existing Starlette test-client warning. |
| `.venv/Scripts/python.exe -m ruff check .` | Exit 0. |
| `.venv/Scripts/python.exe -m ruff format --check .` | Exit 0. 122 files already formatted. |

Playwright checked viewport widths of 1440, 1280, 768, and 390 px. Manual screenshot inspection covered the landing page, overview in both themes, real image and video results, spatial views, model evidence, and system status. Screenshots remain under the ignored `frontend/test-results/visual/` directory. The Playwright suite checked mobile navigation with the keyboard and theme persistence after reload.

## Follow-up verification

The Phase 7 baseline was pushed to `main` as `bab2a1b`. The interface refinements below were verified in the local workspace.

- The light theme uses a sage palette, and the dark theme uses deeper greens with related accents. The sidebar groups flock monitoring separately from lab and system links. A vertical line connects the navigation icons, the active page has a clear marker, and the henhouse illustration blends into the lower sidebar. Georgia is used for display headings and Inter for interface text.
- The background light moves between two positions over seven seconds per direction. It eases into each turn and stops when the system requests reduced motion. Edge verification covered both themes, desktop sidebar collapse, keyboard navigation on mobile, and a visible change in background pixels between animation endpoints. The production build passed.
- A local dashboard build initially contacted the API on the test port `8079` and showed it as offline. After rebuilding and restarting the dashboard, the served frontend used port `8000`, where the readiness endpoint returned `ready`.
- A source video with the `.mp4` extension had an `IMKH` header and failed upload validation before a job was created. FFmpeg copied its video stream into a separate MP4 container without re-encoding or trimming it. The resulting file was accepted by FastAPI and reached `SUCCEEDED` with 88 sampled frames at 2 FPS and stop reason `end_of_stream`. This was a separate check from the 61-sample browser run above.

## Limits and next phase

Real inference and playback were verified on local Windows with Edge and ONNX CPU. Other browsers and browser-to-CUDA integration remain unverified in this phase. Browser-compatible playback depends on a local FFmpeg build with VP9 encoding. Analysis artifacts expire under the local service policy. Density and concentration are relative image-space measurements. Field video counting accuracy, physical stocking density, and welfare classification remain unevaluated.

Direct video uploads require a readable MP4 container and are limited by default to 100 MB and 120 seconds per file. The `.mov`, `.avi`, `.mkv`, `.webm`, and `IMKH` input formats remain outside direct upload support. The selected model detects one class, `Chicken`. Footage from new cameras can be processed within the same limits, with accuracy dependent on the footage. Broader upload support and additional detection classes were discussed as future work.

Phase 8 can use the dashboard and test suite as an integration baseline after separate authorization. Production authentication, infrastructure, and public deployment remain future work.
