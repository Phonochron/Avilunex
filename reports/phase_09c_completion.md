# Phase 9C static showcase deployment

**PASS for the public static showcase.** The owner approved the inventory and target. Candidate B v0.9.0 passed Phase 9B for the static export. The earlier standalone audits retain their original results. Backend security is **FAIL** and public inference is **BLOCKED**.

## Publication inventory

- Source commit `0eeb27a5c2552b7a3ea24b7bd842dc59675a98ec`. The current export inputs have no tracked differences from this commit. The existing export matches the Phase 9B file count and byte total. Phase 9B did not record a manifest digest for retrospective byte comparison.
- Exact publication payload `frontend/out`, 249 files and 2,170,808 bytes. Its SHA-256 manifest digest is `a18fc7f3f32112ff1c9ed29d3a82c57f97e9670b99375c7356986010c02e7f53`. Each manifest line contains the file SHA-256, two spaces, the export-relative POSIX path and LF, sorted by path.
- The payload includes the seven application routes, static browser assets, and 179 notice and attribution files under `/notices/`. Inventory and targeted credential-pattern checks found no native runtime, model weights, excluded media or matching credentials.
- The generated Vercel routing config serves the seven directory indexes and returns HTTP 404 for missing files. The staged output contains static files only and has no Functions directory.

## Target and rollback

The dedicated `monarch113s-projects/avilunex-showcase` project serves [the public showcase](https://avilunex-showcase.vercel.app). Deployment `dpl_CkwQApYxwj82pTUMd2abqjVeEo1v` is READY. The approved export was reused without rebuilding. The first upload failed with `fetch failed`. The retry succeeded using Vercel CLI prebuilt archive mode. The CLI's automatic repository-link attempt failed, and the project has no Git connection. The deployment file API lists the single uploaded CLI archive. The prebuilt archive was staged with only the 249 approved static files and routing configuration, with no Functions directory or environment files.

Edge verified all seven HTTPS routes by direct navigation and refresh, three chart tooltips, mobile navigation at 390 px, and theme persistence after reload. There were zero unexpected or inference requests among 282 browser requests. The four excluded assets, `/api/health` and `/.env.local` returned HTTP 404. Attribution, dependency inventory and Inter license returned HTTP 200. All seven route HTML bodies and two notice files matched the approved local export by SHA-256. The deployment API reports the archive as a single file, so server-side verification of individual entries relies on the prepared inventory and the HTTP checks above.

For a later regression, restore the previous verified production deployment. If the initial release must be withdrawn before there is a previous deployment, pause the dedicated project and verify the public URL is unavailable.
