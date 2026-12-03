# Phase 9C.1B secure inference runtime

**BLOCKED.** v0.9.0. Backend security remains **FAIL** and public inference remains **BLOCKED**. The Candidate B deployment was left in place.

## Candidate and vulnerability review

The [verification inventory](release/secure_runtime_verification.json) groups the preserved candidate scan by CVE, runtime package, installed version, severity and recorded fixed version. Its 10 critical and 382 high matches cover 2 unique critical and 68 unique high CVEs across 40 packages. No candidate row lists a fixed version. The two critical findings were checked against vendor trackers. Other rows remain scanner findings pending individual applicability and a fresh scan.

| Finding | Vendor status and runtime reachability |
| --- | --- |
| CVE-2026-135736, FFmpeg `7:7.1.5-0+deb13u1` | Nine package matches. Debian still marks Trixie and Bookworm vulnerable. Ubuntu 24.04 and 26.04 have evaluation pending. The fixed application command uses a local MP4 input and VP9 output without the affected configurable filter. Direct reachability is unproven. OpenCV's bundled decoder needs its own native inventory. [Debian tracker](https://security-tracker.debian.org/tracker/CVE-2026-135736) · [Ubuntu tracker](https://ubuntu.com/security/CVE-2026-135736) |
| CVE-2026-6653, libxml2 `2.12.7+dfsg+really2.9.14-2.1+deb13u3` | Debian marks Trixie and Bookworm vulnerable. Debian testing/unstable lists `2.15.4+dfsg-1` fixed. The application exposes JPEG, PNG and MP4 input, with no explicit XML parser route. Transitive native reachability is unverified. [Debian tracker](https://security-tracker.debian.org/tracker/CVE-2026-6653) |

Retain Debian 13 slim as the working validation candidate because Phase 9B verified Python 3.11.18, ONNX Runtime CPU 1.23.2, the locked OpenCV headless 5.1.0.95 package and FFmpeg VP9 playback. It is still unsuitable for release under the existing gate. A move to Ubuntu LTS lacks evidence of a fix for the critical FFmpeg finding. Debian testing or ad hoc FFmpeg compilation does not satisfy the supported-runtime requirement. FFmpeg is required for the browser WebM companion, and OpenCV handles input decoding and the primary annotated MP4. There is no explicit FFprobe invocation in this media path. Check distro and wheel license notices and the complete native dependency graph before replacing or trimming either codec path.

## Implemented and verified locally

- The playback subprocess admits only local file input, selects the MP4 demuxer and first video stream, and strips copied metadata and chapters. The existing subprocess timeout and incomplete-file cleanup remain in use. This restricts FFmpeg protocol selection. OS-level isolation for uploaded media still requires a restricted worker.
- Existing image guards verify JPEG/PNG format, pixels, channels and single-frame input before full decode. The portfolio profile caps image uploads at 5 MB, video uploads at 25 MB, decoded frames at four million pixels, videos at 30 s, sampled frames at 60 and job time at 120 s. Cooperative job checks are insufficient to kill a stuck native decode call.
- Targeted Windows pytest passed 12 tests across portfolio auth/CSRF/ownership, API security and video bounds, with one existing dependency deprecation warning. The separate new FFmpeg argument/timeout regression passed using a mocked subprocess. Ruff lint and formatting passed for the two changed Python files. A real FFmpeg/VP9 regression was not run this phase.
- The authorized ONNX file matched the committed SHA-256. The provisioning check opened the CPU provider with 640 px input, 0.45 confidence, 0.50 NMS IoU, class 0 Chicken and 150 maximum detections.

## Linux verification blocker

Docker Desktop was started, but `docker version` still reported that `dockerDesktopLinuxEngine` could not be found. No build, fresh scan, native runtime inventory, Linux isolation test, inference parity run, or 2 vCPU/4 GB resource benchmark was completed. Phase 9B measurements and parity remain historical. The prior Compose specification declares non-root execution, read-only root and model mount, capability dropping, restricted tmpfs and CPU/RAM/PID limits. These controls were not reverified on a Phase 9C.1B build.

Restore the Linux engine and supported security packages first. Build and scan the exact candidate, including native code linked or bundled in the OpenCV wheel. Before hosted use, move untrusted image/video decode into a separate unprivileged worker with no network or model mount, bounded scratch and hard process deadlines. Verify timeout and cancellation cleanup and exercise the API, frontend, gateway and worker sequentially on a constrained local host. Compare against the prior Windows reference using [predeclared parity tolerances](../docs/CONTAINERIZATION.md#validation-and-parity) and verify playback and artifact downloads before reassessing the gate.
