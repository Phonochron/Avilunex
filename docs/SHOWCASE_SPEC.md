# Standalone showcase

The standalone showcase preserves the dashboard navigation and visual theme. The Model Performance Lab uses a bundled, traceable snapshot of historical results. The remaining workspace routes describe the corresponding workflow and link to local inference instructions. The demo uses numerical verification evidence. Demonstration imagery and video are unavailable pending asset clearance.

```powershell
.venv/Scripts/python.exe scripts/export_showcase_evidence.py --check
Set-Location frontend
npm.cmd run build:showcase
python -m http.server 3003 --bind 127.0.0.1 --directory out
```

Publish only the contents of `frontend/out` on a static host that serves directory indexes. The export strips local public assets and includes attribution in `out/notices`. Move a previous `out` aside before exporting again. Local mode continues to use the standalone build.

The evidence exporter validates committed input blobs against the Phase 9A source commit and records their SHA-256 hashes. The snapshot preserves split and method labels and keeps metrics from different protocols distinct. The displayed counts refer to visible birds or video frames. They carry no field accuracy guarantee. Missing benchmark tables render an unavailable notice.
