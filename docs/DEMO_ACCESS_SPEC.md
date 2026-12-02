# Demo access

Use a same-origin HTTPS gateway for the dashboard and API in a future authorized deployment. The API listener stays private. An explicit loopback HTTP origin is supported for local validation. The trusted local profile retains its existing workflow.

Portfolio mode authenticates a shared server-only access code and issues an independent opaque session to each browser. Session tokens are hashed in a bounded in-process store and expire after 30 minutes. Logging in rotates any existing session. Logout revokes it. All sessions expire on API restart. State-changing requests require the configured Origin and a custom request header. CORS does not grant access. The response's session revision only scopes the frontend's ephemeral history. The API does not accept it as a credential.

Inference and job endpoints require a session. SQLite jobs retain a nullable owner identifier across restarts. Legacy jobs have no owner and are inaccessible in portfolio mode. Unowned, unknown and foreign jobs receive the same response. Status, results, cancellation and artifact requests share the same authorization rule. Artifacts are private and bypass public caches, including Range responses.

This protects against anonymous requests, cross-session reads and ordinary browser CSRF. A shared code is appropriate only for an approved demo audience. Global login and submission windows bound attempts across sessions. Forwarded addresses are not used. The profile requires a single API process and one dedicated artifact store.

| Limit | Portfolio default |
| --- | --- |
| Image and video upload | 5 MB and 25 MB |
| Decoded image or frame | 4 million pixels |
| Video analysis | 30 seconds, max 2 FPS, 60 samples and 120 seconds processing time |
| Active and pending work | 1 image slot, 1 video worker, 2 queued videos, 1 active video per session, 2 multipart upload slots |
| Request attempts | Per session per hour 10 images and 2 videos. Global per hour 40 images and 8 videos. Global logins 8 per 5 minutes. |
| Storage and retention | 500 MB global. Completed jobs are eligible for cleanup after 30 minutes. The worker sweeps when idle and between jobs. |

Video analysis reports a partial result when the time or frame bound cuts off processing. Failed submissions may consume admission quota. Storage is globally bounded with per-session request limits. There is no separate per-session byte reservation. Logout revokes access immediately and ordinary artifact maintenance deletes expired outputs. A long-running active job remains protected from the cleanup sweep. Rate limits and sessions reset on a restart and are scoped to a single process. Access to pre-restart portfolio jobs requires a separate operator retention procedure.
