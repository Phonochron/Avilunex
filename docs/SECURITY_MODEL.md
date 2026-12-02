# Security model

## Trusted local profile

The supplied launcher binds to loopback. The API uses one process, a bounded video queue, an image slot, multipart size and concurrency limits, decoded pixel limits, explicit local origins, and a storage quota. Upload names are assigned by the service. Artifact names are allowlisted and resolved inside the job folder. FFmpeg receives a fixed argument list and uses service-owned paths. Errors sent to clients omit private exceptions.

Loopback access assumes a trusted machine and local account context. Job identifiers are references. The service has no ownership authorization and no per-client request-rate enforcement. Retention runs on new submissions, and cancelled or interrupted work does not resume. SQLite recovery marks queued and running jobs failed on restart. These controls suit a single trusted operator.

## Deployment candidate

The supplied launcher rejects `--profile deployment` before creating the service. Public operation requires a separate authenticated trust boundary, server-validated ownership checks for job status, results, cancellation and artifacts, explicit origins, per-client limits, decoder isolation, retention independent of traffic, and operational monitoring. Any future cookie-based design also needs CSRF defenses and secure cookie settings. Keep privileged credentials server-side.

The smallest candidate is an authenticated demo behind a same-origin gateway, with a server-verified user identity attached to every job. The service must check that identity before serving results, files, or cancellation requests. No registration flow is required for a demo with an approved operator. Protect direct backend access so the gateway cannot be bypassed. This is a design proposal for Phase 9.

Findings for public use are high severity for missing authentication and job ownership, and medium severity for missing per-client limiting and maintenance independent of submissions. The current gate is disabled. The corresponding ownership and rate tests require a future protected implementation. See the [release checklist](RELEASE_CHECKLIST.md).

The optional ONNX export package had four high, seven medium and one low advisory. The optional PyTorch stack had one high and two low GitHub advisories and one PYSEC advisory without a GitHub severity in this audit. The high-severity PyTorch advisory concerns loading an untrusted checkpoint. Avilunex verifies its frozen checkpoint and does not accept model files through the API. [PyTorch advisory](https://github.com/advisories/GHSA-63cw-57p8-fm3p) · [Measured dependency audit](../reports/system/security_results.json)
