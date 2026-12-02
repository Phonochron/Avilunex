# Phase 9A production readiness

Version 0.9.0. Starting commit `73f9664d43a7e516d2f600255504acdbca6d853b`.

**Hosting technical readiness is CONDITIONAL. Public inference authorization is UNRESOLVED.** The protected profile was implemented for controlled loopback. The target host still needs platform-specific decoder isolation, native dependency inventory, secure gateway settings and operational checks. Select **Candidate B**, a portfolio showcase with clearly labeled results and local inference, subject to asset and publication approval. Phase 9B remains separately authorized.

**Phase 9A technical gate: PASS for the controlled verification scope.**

## Runtime and provisioning

- A clean locked Windows CPU environment installed 28 packages under Python 3.11.9 and uv 0.13.10. It occupied 280,224,087 logical bytes. Installed inventory and import checks excluded PyTorch, Torchvision, Ultralytics, ONNX exporter, MLflow, notebooks, desktop OpenCV and CUDA packages.
- An authorized local copy of the ONNX export and sidecar initialized `CPUExecutionProvider` in that environment. Missing or altered model files are rejected. Availability checks return 503 when initialization fails. The authorized acquisition channel for new operators remains unresolved.
- YOLO11n remains frozen at 640, FP32, confidence 0.45, NMS IoU 0.50, max 150 detections, with class `0 → Chicken`. Checkpoint SHA-256 is `73ede7bc2c4aca8aa333985737db81072524564637a038d6677826546cfc4359`. ONNX SHA-256 is `b1634d812acd9a4a179b24373b39845658726d6e312633171bc64da8f9cc071e`.
- Two ChickenDet validation images from different camera groups produced **22 and 29 visible detections**, with matching grid totals. Two local NESTLER recordings produced **61 and 140 sampled frames** with readable exports. Both profiles matched exactly on the compared image detections, confidence, boxes, classes, grids, density, concentration, sampled timestamps, temporal analytics and artifact contents apart from timing fields. This checks software parity on representative inputs. Field video counting accuracy remains unevaluated.

## Access and dependency audit

The portfolio profile uses independent server sessions, HttpOnly cookies, CSRF checks, SQLite ownership, private-cache headers, upload and decode limits, a bounded queue, per-session and global request quotas and periodic cleanup. The browser and API test suites exercise owner access and cross-session denial for status, results, cancellation, exports and HTTP Range. A shared access code and in-process state limit this profile to one approved demo process. See [Demo access](../docs/DEMO_ACCESS_SPEC.md) and [security evidence](release/security_verification.json).

| Audit | Result | Treatment |
| --- | --- | --- |
| Locked CPU production packages | 0 advisories across 26 audited packages | Installed runtime inventory recorded |
| npm production | 0 reported advisories | Production dependency scope only |
| ONNX exporter | 12 advisories in ONNX 1.20.1 | Excluded from serving. Keep the trusted offline exporter separated. |
| Research and CUDA | 4 advisories in Torch 2.9.1+cu128 | Excluded from CPU serving. Keep local research restricted to trusted inputs. |
| Native media | Partial inventory | Record known codec-library versions. Verify host-specific advisories and decoder isolation before public hosting. |

See the [advisory-by-advisory inventory](release/dependency_audit.json), [rights matrix](../docs/LICENSE_COMPLIANCE.md) and [licensing decision](release/licensing_decision.json).

## Performance

The same limited workload succeeded for 10 images and one short video per profile. Local versus portfolio image HTTP P95 was **251.73 ms versus 228.56 ms**. Job-status median was **4.01 ms versus 4.23 ms**, the 256-byte Range median was **6.85 ms versus 7.44 ms**, and single video submissions took **146.73 ms versus 178.96 ms**. Portfolio login took **2.14 ms** and session status median was **1.46 ms**. An eleventh image returned 429 with `Retry-After`. Request-sampled peak process RSS was **434.68 MiB versus 414.47 MiB**. These are single loopback runs, and process RSS excludes the gateway and browser. They do not demonstrate a performance gain or directly replicate the previous 50-request image P95 of 370 ms. Exact timings, hashes and the reproduction protocol are in the [readiness evidence](release/production_readiness.json) and [runtime specification](../docs/PRODUCTION_RUNTIME.md).

## Verification commands

| Command or run | Exit | Evidence |
| --- | ---: | --- |
| `uv --no-cache sync --locked --no-default-groups --group production` | 0 | Fresh Python environment, 28 installed distributions |
| `uv --no-cache lock --check --offline` | 0 | Resolved the locked graph of 169 packages |
| `npm ci --prefix artifacts/api/phase9a-npm --no-audit --offline=false` | 0 | Fresh lockfile install, 451 packages for this host |
| `python scripts/verify_release.py` | 0 | Version plus frozen source and export checksums |
| `python scripts/verify_model_provisioning.py --model PATH` | 0 | Approved local copy initialized the CPU provider |
| `python scripts/verify_production_runtime.py --model PATH --reference BASELINE ...` | 0 | Both representative pairs passed exact parity checks |
| `python -m pytest -q` | 0 | 103 passed on the local environment |
| `ruff check .` and `ruff format --check .` | 0 / 0 | Lint passed and format check verified 149 files |
| `npm run lint`, `npm run typecheck`, `npm test` | 0 / 0 / 0 | ESLint, TypeScript and 7 frontend unit tests passed |
| `NEXT_PUBLIC_API_BASE_URL=/ npm run build` | 0 | Portfolio production build passed |
| `npm run build` with the local origin | 0 | Local production build passed |
| `npm run e2e -- dashboard.spec.ts` | 0 | Edge, 7 passed, 0 failed, 0 skipped |
| `npm run e2e -- portfolio.spec.ts` | 0 | Edge, 1 passed, 0 failed, 0 skipped |
| `python scripts/serve_api.py --profile portfolio --model PATH` without demo configuration | 2 (expected) | Launcher rejected startup before opening a listener |

The final automated inventory was 103 Python tests, 7 frontend unit tests and 8 Edge tests, with zero failures, skips, or blocked tests in that scope. The test client emitted a Starlette deprecation warning. Target-host and other browser configurations were outside this final run.

The Node unit suite uses the local client defaults. The portfolio build uses a browser origin and was verified with a real browser. An initial local browser run used a mismatched build. A subsequent isolated run exposed a fixed port in the mocked CORS response. The final run used the configured browser origin, a dedicated API and a separate frontend installation.
