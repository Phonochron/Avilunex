# Security model

## Trusted local profile

The supplied launcher binds to loopback. The API uses one process, a bounded video queue, an image slot, multipart size and concurrency limits, decoded pixel limits, explicit local origins, and a storage quota. Upload names are assigned by the service. Artifact names are allowlisted and resolved inside the job folder. FFmpeg receives a fixed argument list and uses service-owned paths. Errors sent to clients omit private exceptions.

Loopback access assumes a trusted machine and local account context. Job identifiers are references. The service has no ownership authorization and no per-client request-rate enforcement. Retention runs on new submissions, and cancelled or interrupted work does not resume. SQLite recovery marks queued and running jobs failed on restart. These controls suit a single trusted operator.

## Protected portfolio profile

Phase 9A adds a loopback-validated `portfolio` mode with server-side sessions, CSRF enforcement, SQLite job ownership, private artifacts and bounded quotas. The launcher still rejects `--profile deployment`. Keep the public-facing gateway separate and block direct API access. Target-host HTTPS, process isolation for native decoders, operational monitoring and public-use approval remain release gates. See [Demo access](DEMO_ACCESS_SPEC.md) and the [release checklist](RELEASE_CHECKLIST.md).

The optional ONNX export package had four high, seven medium and one low advisory. The optional PyTorch stack had one high and two low GitHub advisories and one PYSEC advisory without a GitHub severity in this audit. The high-severity PyTorch advisory concerns loading an untrusted checkpoint. Avilunex verifies its frozen checkpoint and does not accept model files through the API. [PyTorch advisory](https://github.com/advisories/GHSA-63cw-57p8-fm3p) · [Measured dependency audit](../reports/system/security_results.json)
