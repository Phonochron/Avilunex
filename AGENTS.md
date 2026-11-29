# Avilunex development rules

- Follow the phase boundaries in docs/ROADMAP.md. Stop after Phase 0 and wait for explicit Phase 1 authorization.
- Prioritize correctness over feature quantity.
- Never fabricate metrics, datasets, test outcomes, or model predictions.
- Keep the independent test set out of model and threshold tuning.
- Preserve dataset provenance and record source versions, checksums and split decisions.
- Use modular, testable Python code. Use notebooks for exploration and modules for reusable implementation.
- Record architecture decisions and assumptions in docs/DECISIONS.md.
- Preserve unrelated user files and never expose secrets.
- Obtain approval before destructive, paid, or externally consequential actions.
