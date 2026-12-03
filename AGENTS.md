# Project instructions

- Follow phase boundaries; Phase 0 contains no dataset processing, trained models, API, or dashboard. Ask before later phases, publishing, or pushing.
- Use the src layout and small, modular components; avoid unnecessary abstractions and dependencies. Use Python 3.11, readable code, type hints for public interfaces, and Ruff. Use uv and the committed lockfile for dependency management; verify a locked sync and project-local checks before treating the environment as reproducible.
- Add meaningful tests for behavior and edge cases; run relevant tests and lint before reporting success. Keep README and architecture/decision documentation current.
- Record configurations, seeds, data versions, environment, code revision and experiment outputs for reproducibility. Never fabricate results or imply a plan has been implemented.
- Preserve raw data and provenance; never commit datasets, weights, secrets, environments or credentials. Verify licenses before use. Keep derived data traceable.
- Prevent leakage by defining and checking splits at the relevant independent source/group level before training; do not tune on the test set. Record experiment runs and evaluate on an untouched test set with clearly defined metrics and limitations.
- Visible detections are not total flock counts. Density and crowding are not validated welfare measurements.

## UI design freeze

The approved Avilunex Version A design is frozen. Future backend, deployment, authentication, dependency, testing, and infrastructure tasks must preserve the existing visual identity.

Do not modify colors, typography, layout, navigation, spacing, illustrations, animations, or component styling without explicit owner approval. Functional corrections must use the smallest necessary UI changes. Any visual deviation must be documented and approved. See [the visual baseline](docs/UI_BASELINE.md).
