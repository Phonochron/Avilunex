# Phase 9B release infrastructure and reproducibility

## Final assessment for Candidate B

### Static export decision

Candidate B **PASS** for the verified static export. One build produced the seven application routes in `frontend/out`. Edge loaded all seven through Python's static server with zero unexpected or inference requests out of 202. Recorded chart tooltips worked on image, video, and spatial routes. All four excluded asset URLs returned HTTP 404. Inventory and targeted credential-pattern inspection found no server entry point, native binary, model weights, restricted assets, or matching secrets. The local assets remain in `frontend/public`.

The npm advisory service returned no matches for 45 package-version inputs or the vendored React canary cohort found in the browser chunks. The package inventory is a conservative browser dependency list, supplemented by the matching Next.js vendored notices. The final export contains 249 files and 2,170,808 bytes, including 179 notice and attribution files. The audit applies to this artifact. Backend security remains **FAIL** and public inference remains **BLOCKED**.

### Publication audit of build `cL-5AA_UpzqdVl85ytV53`

**HOLD.** The npm bulk advisory endpoint returned no matches for the 12 exact package names and versions extracted from the standalone tree. The only shipped native executable is `sharp-win32-x64-0.35.6.node`. Its SHA-256 matches the installed package copy (`3933d113bc5653963df1243ee35ee7ee35ec88fbcB6d9e59e8c2e84bd09246a9`, case-insensitive). The standalone Sharp import fails with `ERR_DLOPEN_FAILED`. The installed upstream package contains `libvips-42.dll` and `libvips-cpp-8.18.8.dll`, and neither DLL is present in the release tree. No native advisory scanner was available, so the npm result establishes package advisory coverage only.

Added 131 upstream Next.js vendored notice files to the existing 14 package notices. The artifact now contains 1,808 files and 24,351,422 bytes. The browser bundles have no source maps in the retained build, so complete browser-to-notice mapping remains open. The package declarations for `@next/env` and `client-only` identify MIT terms, and their standalone upstream attribution still needs confirmation. Native distribution obligations must be assessed against the files included in the next publication candidate. See the [publication notices](../docs/SHOWCASE_PUBLICATION_NOTICES.md).

The verified routes and asset-exclusion evidence still apply to the retained build. The backend security gate remains **FAIL** and public inference remains **BLOCKED**. No commit was created.

Current build `cL-5AA_UpzqdVl85ytV53` passed all seven Edge routes with 152 requests and zero unexpected requests. All four excluded asset URLs returned HTTP 404. Recorded image, video and spatial grid-total charts rendered. Production npm audit returned zero advisories. Publication remains **HOLD** pending exact artifact security and complete bundled license and native distribution review. Backend security is **FAIL** and public inference is **BLOCKED**.

Publication remains **HOLD**. The retained showcase build `okK_4gEL_fcTMRd3IFk6j` passed the seven-route Edge network verification with zero unexpected requests across 218 observed requests and no upload inputs. Both excluded asset URLs still returned HTTP 200. Shipped notices and exact-artifact security verification remain open. The backend security gate remains **FAIL** and public inference remains **BLOCKED**. No commit was created.

| Scope | Decision |
| --- | --- |
| Local functional readiness | **PASS** for the previously tested Windows and Linux Compose workflows. |
| Public backend security | **FAIL** under the existing container gate. Public inference remains **BLOCKED**. |
| Standalone showcase publication | **BLOCKED**. The historical backend-off showcase test passed. The retained standalone output renders the local profile, so its package inspection cannot certify a publication bundle. |

The revised release scope is a standalone portfolio site with project text, historical aggregate evidence and individually cleared graphics. Public uploads, inference, job storage, model files and dataset media are outside this scope. The [showcase artifact audit](release/showcase_publication_assessment.json) records the observed dependency and asset footprint. Before publication, confirm owner authorization for the site and project code, clear the henhouse illustration and brand mark, confirm the intended use and attribution for the benchmark excerpts, assemble third-party notices for the exact deployment bundle and platform, and verify the approved showcase artifact's mode, contents and security. No image was rebuilt and the prior test and Trivy evidence remain in place.

The local container release gate is **FAIL** because both images have high and critical advisories. Docker Desktop Linux Engine 29.8.1 and Compose 5.5.1 respond. Both Ubuntu and docker-desktop report WSL 2 in the running state. A disposable container with networking disabled reported Linux x86_64 and Python 3.11.14. Docker exposes 16 logical CPUs and 6,050,156,544 bytes of memory to its VM. Compose configuration validation passed.

The standalone showcase gate is **PASS** for Windows and Edge. The build rendered all seven routes with the API stopped. Edge found zero inference or health requests, no upload inputs, and verified historical evidence, responsive navigation and theme persistence. The standalone startup serves the traced assets and uses the same entry point as the planned container.

Starting and ending HEAD `c5b3ec69a34819483af615c7b026c2b27dfefad1`. Version `0.9.0`. The Phase 9B release commit remains conditional on clearing the local release gate.

| Verification | Observed result |
| --- | --- |
| Compose configuration and registry manifest digests | Passed |
| Backend and frontend image builds | Passed. Docker reported 1,375,662,882 and 388,802,456 bytes after unpacking. |
| Linux runtime inventory | 27 locked Python packages, Python 3.11.14, ONNX Runtime 1.23.2 with CPUExecutionProvider and FFmpeg 5.1.9-0+deb12u1 |
| Model provision and security controls | Frozen digest matched. Opening the model for write returned EROFS. Both services ran non-root with seccomp, no new privileges and no effective capabilities. |
| Container inference and parity | Passed on a ChickenDet validation image and a verified NESTLER six-second clip. Both platforms produced 22 detections and 12 sampled frames. Minimum box IoU was 1.0. Confidence and timestamp differences were zero. |
| Container browser | 7 Edge tests passed, including real uploads, rendered outputs, artifact retrieval, playback and seeking. |
| Resource limits and recovery | Observed both cgroup limit sets. One image just above the upload limit returned 413, and the sixth video submission returned 503 while a concurrent image succeeded. After a forced API stop, the interrupted job failed cleanly, its temporary upload was removed and 13 completed jobs remained. |
| Windows frozen checksums and model artifact policy | Passed |
| Python suite and quality checks | 103 passed, 0 failed, 0 skipped, Ruff passed |
| Frontend unit suite and quality checks | 7 passed, 0 failed, 0 skipped, ESLint and TypeScript passed |
| Windows local and showcase production builds | Passed |
| Standalone showcase Edge | 1 passed, 0 failed, 0 skipped |
| Local dashboard Edge with the frozen model and actual media | 7 passed, 0 failed, 0 skipped. Includes image inference, video jobs, artifact reads, playback and seeking. |
| Python production and npm production advisories | Zero reported advisories in the scanned dependency scopes |
| Image advisories | Trivy backend reported 491 HIGH and 24 CRITICAL matches. Frontend reported 76 HIGH and 5 CRITICAL matches. Counts are package–advisory pairs and can include a CVE repeated across related packages. |
| CI | CONFIGURED. Functional and image scan commands were reproduced locally. Remote execution remains unverified. |

The Linux stack reached Compose readiness in 18.68 seconds following engine recovery. The API reached readiness again in 11.15 seconds after the controlled crash. Idle memory was 142.5 MiB for the API and 42.76 MiB for the frontend. Sampled workload peaks were 401.0 MiB and 151.8 MiB. Docker reported peak CPU samples of 204.86% and 88.84%. The cgroup quota was 200,000 microseconds per 100,000 microseconds for the API and 100,000 per 100,000 for the frontend. Brief sampled CPU percentages can exceed the corresponding sustained quota. Across ten image requests, median HTTP latency was 176.25 ms and P95 was 275.29 ms. The job volume grew from 5,557,381 to 7,997,196 bytes during the benchmark.

Browser coverage for this phase is Microsoft Edge. The container dashboard run used the local profile. The rotated Docker daemon interrupted an earlier startup attempt. Windows subprocess regression checks also timed out during the concurrent image builds, then the complete Python suite passed all 103 tests after those builds.

In a separate protected Linux container, a signed-in owner received HTTP 206 for an image artifact byte range. A second session received 404 for the same request and a state-changing request without CSRF received 403.

The backend scan reported available fixes for 50 matches, with critical findings in OpenSSL, GnuTLS and Perl among the patchable entries. Several FFmpeg-family records had no fixed Debian package listed in the scan. The frontend scan reported available fixes for 48 matches, including Perl and the npm CLI's tar package. The image inventory includes bundled tooling and operating system libraries outside the source-level uv and npm audit scopes. Full image output followed an initial timeout and retry. The release gate requires patched and reviewed runtime images followed by a fresh scan. The tested Compose stack was stopped and its test volume preserved.

The [baseline advisory inventory](release/container_advisories_baseline.json) groups findings by image and package, with the CVE, severity, installed version, and fixed version for each unique record. A null fixed version means Trivy did not report a fix for that package in the scanned image. The original scan archives and Docker tags were preserved. The remediation candidates use digest-pinned Debian 13 bases with distribution updates. The frontend runtime copies the Node executable and traced application from the build stages. The backend mounts uv only during the locked dependency install and removes the global pip toolchain before runtime.

Both candidates built sequentially. The backend reports Python 3.11.18 and FFmpeg 7.1.5-0+deb13u1. The frontend reports Node.js 24.23.0. Runtime checks confirmed that npm, Yarn, GCC and Make are absent from the frontend and that pip and uv are absent from the API. Edge passed the targeted video regression against the two candidate containers. Windows-to-Linux parity passed again on the same image and video, with 22 detections, 12 sampled frames, minimum box IoU of 1.0, zero confidence and timestamp deltas, and identical density raster digests.

| Image | Baseline critical / high | Candidate critical / high | Candidate findings with a reported fix |
| --- | ---: | ---: | ---: |
| API | 24 / 491 | 10 / 382 | 0 |
| Frontend | 5 / 76 | 0 / 50 | 0 |

Both candidate Trivy scans returned exit code 1 under the original gate. Nine API critical matches refer to FFmpeg-family packages for CVE-2026-135736. One refers to libxml2 for CVE-2026-6653. Debian still marks both issues as vulnerable in Trixie. The [candidate inventory](release/container_advisories_candidate.json) lists all remaining package matches and fix availability. HEAD remains `c5b3ec6` and the security gate remains **FAIL**. [Debian FFmpeg advisory](https://security-tracker.debian.org/tracker/CVE-2026-135736) · [Debian libxml2 advisory](https://security-tracker.debian.org/tracker/CVE-2026-6653)

Historical showcase evidence comes from the Phase 9A commit and earlier benchmark artifacts present in that revision. The exporter records content checksums and preserves the source protocol labels. The [release inventory](release/release_inventory.json) and [proposed notices](../docs/THIRD_PARTY_NOTICES.md) record the asset and license decisions.

Inspection of all 20 API and 9 frontend image layers found no restricted project artifacts. The API layers contain the base image's public certificate bundle and three sample graphs shipped by ONNX Runtime. Gitleaks found no leaks in 16 Git commits.

Showcase publication, public inference, model redistribution and the source license decision remain **UNRESOLVED**. Phase 9C readiness remains blocked pending Linux verification and publication decisions.

See the [container guide](../docs/CONTAINERIZATION.md), [showcase startup](../docs/SHOWCASE_SPEC.md), [container verification](release/container_verification.json), [CI verification](release/ci_verification.json) and [showcase verification](release/showcase_verification.json).
