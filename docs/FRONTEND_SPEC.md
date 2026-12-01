# Frontend specification

The Next.js App Router application runs under `frontend/`. It uses TypeScript, Tailwind CSS with shared tokens, Lucide icons, and Recharts. The browser submits media directly to the configured loopback FastAPI service.

| Route | Purpose |
| --- | --- |
| `/` | Product introduction and historical evidence |
| `/workspace` | Service status, workflow shortcuts, and recent job references |
| `/workspace/image` | Stills, detection results, overlays, grid, and artifact downloads |
| `/workspace/video` | Video submission, polling, cancellation, playback, and time series |
| `/workspace/spatial` | Reuse an image or video result and inspect regions and sampled times |
| `/workspace/lab` | Historical architecture, calibration, generalization, robustness, and runtime evidence |
| `/workspace/system` | Live health, readiness, API round-trip latency, model settings, and limits |

## State and contract

`src/lib/api` owns HTTP errors, timeouts, origin checks, uploads, and endpoint helpers. Generate `src/lib/api/generated.ts` from the committed OpenAPI snapshot with `npm run api:generate`. TypeScript also defines analytical payloads whose detailed shapes are represented as dictionaries in OpenAPI. React state owns UI controls, while shared context reports live backend readiness. Browser storage keeps up to 12 job identifiers and local reference dates. It holds no media or artifact payloads. Job polling finishes on a terminal state, four consecutive errors, or a 15-minute polling window. Manual refresh can resume it. Local previews release their object URLs when replaced or closed.

The API bounds uploads and artifacts. The client additionally restricts artifact origins and routes and caps the JSONL preview at 8 MB and 600 records. Expired results show unavailable states. There is no synthetic analysis fallback or third-party media transfer.

The image viewer uses server-rendered overlays. For a local upload without EXIF rotation or mirroring, the boxes-only view draws the API coordinates on a canvas at the image's original size. The entire canvas scales and pans as one layer.

## Video timing

Original time is the source timestamp in `frame_analytics.jsonl`. Annotated playback runs at the sampled export frame rate. The selected source frame maps to its zero-based position among successful exported samples, divided by the export FPS. Failed samples remain visible as gaps in the time-series table and do not consume an export position.

`browser_export=true` requests an optional WebM/VP9 companion derived from the completed sampled MP4. The API checks the derived frame count and records provenance. It continues to serve the original MP4. Range responses support native seeking. FFmpeg must be installed locally and include `libvpx-vp9`. If the derivative is unavailable, the UI attempts MP4 playback and offers a download if the browser rejects the codec. The job can still finish with downloadable analysis results.

## Evidence and interpretation

Live results use the selected model and running inference profile. The Model Performance Lab reads historical Phase 2, 3, and 6 evidence from the benchmark endpoint. The validation and test table comes from the selected model card and retains its recorded precision. Count parity measures backend agreement. Field recording counting accuracy remains unmeasured. Grid and concentration follow visible detections in image space. Relative heatmap intensities depend on the individual image and camera perspective. Video frame records include density statistics and grids.

## Verification

From `frontend/`, run `npm ci`, `npm run typecheck`, `npm run lint`, `npm test`, and `npm run build`. For browser integration, start the FastAPI service with a frozen model artifact and FFmpeg. Set `AVILUNEX_E2E_IMAGE` and `AVILUNEX_E2E_VIDEO` to licensed local fixtures, then run `npm run e2e`. Install Playwright Chromium with `npx playwright install chromium` or select a locally installed browser channel with `PLAYWRIGHT_CHANNEL`. Set the same API base URL for the build and test. Tests skip genuine-media cases if either required fixture is missing. Screenshots and traces stay in ignored `frontend/test-results/`.
