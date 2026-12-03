# Emergency UI and functional recovery

**RECOVERED.** Version 0.9.0. The owner accepted the revised local Version A implementation on 2026-12-03. Visual changes now require explicit owner approval. The preview is loopback-only at `http://127.0.0.1:3000`.

## Accepted design freeze

The [approved baseline](../docs/UI_BASELINE.md) records the straw and olive palette, editorial landing, analysis-first Overview and grouped sidebar with the recent-analysis shortcut. Sidebar animations respect reduced motion. Focused light and dark sidebar snapshots are committed under `frontend/tests/e2e/dashboard.spec.ts-snapshots/`. Real workflow and layout screenshots remain in ignored local evidence at `artifacts/api/recovery-freeze/screenshots/`.

The local recovery changes leave the Candidate B deployment and public inference policy in place. The earlier observations and pre-acceptance verification below are historical.

Final verification passed eight Windows Edge tests, including both frozen sidebar snapshots, responsive routing, genuine image analysis and Windows video playback and seeking. The targeted Python API, provisioning, and security suite passed 19 tests with one Starlette deprecation warning. The exact staged launcher passed Ruff lint and formatting.

## Version A restoration and acceptance evidence

- The owner selected Version A with the original henhouse illustration. The saved Version A comparison in `artifacts/api/emergency-history/current-before/screenshots` matches the centered hero and grouped workspace. The sage and forest color tokens, Georgia and Inter typography, daylight animation, sidebar connectors, four overview metrics and card layout were retained. `63e0ee5` and `a6c4eed` provide the historical shared theme and workspace lineage. `0eeb27a` supplies the centered hero, and `bab2a1b` supplies the illustration.
- `frontend/src/app/page.tsx` and `frontend/src/app/globals.css` restore the original illustration after the metrics in local mode. It is the 1536×1024 project-generated asset described in [the design system](../docs/DESIGN_SYSTEM.md), SHA-256 `0aa6c8a641f6fbff77f37918c19b5dcf064c8bd61ce036fe3176c9cc7d4fcf78`. Commit `0eeb27a` removed the image element. No separate theme-dependent failure was reproducible from the available baseline. The responsive image loads in dark and light and the local standalone production server served the original bytes. The hosted showcase did not change.
- `frontend/tests/e2e/dashboard.spec.ts` verifies actual image loading and ordering below the metrics, waits for fonts, and captures screenshots in separate evidence storage. The 17 screenshots live in `artifacts/api/recovery-version-a/screenshots`. Playwright disables animations for capture, which cancels infinite effects to their starting state.
- The current Windows API responds HTTP 200 on health, readiness, model and benchmarks. The model endpoint reports ONNX CPU and browser playback available. The launcher uses the installed FFmpeg executable explicitly, and the Windows shell resolves FFmpeg and FFprobe through WinGet Links. FFmpeg lists `libvpx-vp9` and FFprobe 9.1 reads the real output as VP9 with 12 frames at 2 fps.
- Edge passed all seven dashboard tests. Genuine image inference produced 22 visible detections and conserved the grid count. The test exercised overlays, boxes, spatial exploration and JSON download. The generated annotated JPEG and JSON also returned HTTP 200 from the job artifact paths. Genuine Windows video analysis passed with progress across reload, MP4/WebM artifacts, actual playback and seek, temporal charts, spatial inspection and ranged downloads. Mocked job-state coverage is separate from those real inference cases.
- The seven routes, responsive layout, mobile nav, both themes, readiness transition, real lab data and system status passed in Edge. The route browser test reported no page errors. Python API, security and provisioning tests passed 19 with one Starlette deprecation warning. Launcher Ruff lint and formatting passed.

Implementation acceptance is the remaining gate. The permanent baseline document, AGENTS freeze rule, final screenshot baseline and recovery commit follow acceptance. Earlier diagnosis below is retained as historical evidence.

## Checkpoint and diagnosis

Starting HEAD was `33433e3`. Branch `checkpoint/pre-emergency-ui` retains that commit, and work is on `recovery/emergency-ui`. Existing dirty and untracked files stayed in the original worktree. Test jobs used separate ignored storage directories. Candidate B and public inference authorization were left in place.

| Reproduced observation | Evidence and cause |
| --- | --- |
| Landing illustration missing in local mode | Edge failed the Phase 7 landing image assertion. Commit `0eeb27a` removed the figure, changed the hero to a single centered column and replaced the illustrated sidebar footer with a gradient. The removal applied in both application modes. |
| Native browser playback unavailable in initial local test | Windows API was ready and completed video inference with 12 samples and an annotated MP4. The result had no browser companion. This session could not resolve the documented FFmpeg prerequisite and the test failed where it expected that companion. |
| Fail-closed profile test timed out under concurrent load | The CLI imported the runtime stack before checking the blocked deployment profile. `scripts/serve_api.py` now validates arguments before importing the serving stack. The existing container-binding worktree edits were preserved. |

## Functional verification

- Before recovery, the existing Edge suite produced five passes and two failures. The real image workflow passed with local ONNX detection, visible counts, spatial overlays, concentration and downloads. The model lab, system status, invalid image handling and offline recovery passed. One passing test uses mocked job states and is limited to UI behavior.
- Reconnected the same local frontend to the retained Linux CPU runtime on loopback with actual FFmpeg, current API source, the read-only frozen model and an isolated job directory. The existing real video Edge test passed after that change, including upload, reload/polling, VP9 playback, source-time seeking, temporal and spatial results, and ranged artifact downloads.
- All seven current routes returned HTTP 200 in a separate Edge run. Mobile navigation and theme switching passed, with no page exceptions or unexpected failed API status codes in that route check.
- Targeted Python security/API tests recorded 16 passes and one startup timeout. The failed launch-profile test passed in isolation after the import change. Protected-mode CSRF and job ownership passed in the targeted API suite. Production protected-mode browser acceptance was outside this local check. Ruff lint and formatting passed for the changed launcher.

## Visual baseline and evidence

`bab2a1b` is the initial Phase 7 UI. `63e0ee5`, inherited by `a6c4eed`, refined the shared theme, CSS and sidebar. Phase 8 `73f9664` did not change frontend source relative to `a6c4eed`. Phase 9A `c5b3ec6` changed access gating, sessions, API client behavior and the video workspace. The core local workflows are independently verified on the recovery branch. A previous full local functional reference is Phase 7 refined, with later Phase 8 and 9A evidence. Historical source comparison does not establish owner preference.

Current before screenshots are under `artifacts/api/emergency-history/current-before/screenshots`. Current after playback and spatial screenshots are under `artifacts/api/emergency-history/current-after/screenshots`. The historical sources were exported into separate directories. Historical compilation hit package resolution errors and timeouts, so this report does not claim a completed historical screenshot comparison. The owner-approved baseline is still unknown. No visual freeze or recovery commit has been made. Restore the chosen presentation selectively after owner acceptance and keep protected-mode controls.
