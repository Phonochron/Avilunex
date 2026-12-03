# Approved Avilunex Version A

The owner accepted the final local implementation on 2026-12-03. The baseline is the recovery commit that introduces this document on `recovery/emergency-ui`. Use `git log --diff-filter=A -1 -- docs/UI_BASELINE.md` to identify it. The visual identity is Editorial Agritech Intelligence.

- **Lineage.** Phase 7 initial `bab2a1b` supplied the original henhouse illustration. `63e0ee5` and `a6c4eed` supplied the refined workspace and typography. `0eeb27a` supplied the centered hero. The approved recovery iterated on these sources rather than reverting to a historical split hero.
- **Typography and palette.** Georgia display headings, Inter interface, and Cascadia Mono stack for technical measurements. Light uses straw `#e8e3d1`, paper `#f1eddf`, and olive `#3b552e`. Dark uses olive-black `#1a2117`, olive surfaces `#252d20`, and accent `#b9cd8d`. Exact tokens in `frontend/src/app/globals.css` are authoritative.
- **Landing and Overview.** Centered editorial headline and historical benchmark strip, then the original local henhouse illustration beside the spatial-analysis introduction. Overview puts Image and Video Intelligence and recent references first, with current model and runtime on the right. On narrow screens they stack in that order.
- **Navigation.** Rounded, inset sidebar with Flock Monitoring and Lab & System groups, icon connectors, active marker and a recent-analysis shortcut. The local shortcut opens the latest result or starts image analysis. The desktop rail collapses to icons, and the mobile drawer closes on selection.
- **Motion.** Retain the seven-second ambient daylight effect, subtle sidebar glow, short mobile entry and active-icon transitions, and reduced-motion overrides.

## Verification references

Baseline screenshots for Windows Edge are in `frontend/tests/e2e/dashboard.spec.ts-snapshots/`. Compare the sidebar in both themes with reduced motion. The local acceptance screenshots for landing, overview, mobile layouts and real workflows are in `artifacts/api/recovery-freeze/screenshots/`. Keep screenshots that contain real analysis media in ignored local storage.

Any intentional deviation requires explicit owner approval. The approval applies to the local recovery UI. The deployed Candidate B artifact and public inference policy remain separate.
