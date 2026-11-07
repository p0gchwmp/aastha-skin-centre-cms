# Studio Cut v2 — preservation and baseline

Intake began 7 November 2026; local build continued 8 November (Asia/Calcutta).

## Verified source

- Original checkout `C:/Projects/aastha-skin-centre-cms`: `e4243a8e74a580fcefef3d011ddb5c42c9aebbe4`, branch `codex/aastha-sitewide-visual-enrichment`, 41 commits beyond handoff, tracked clean. A fresh private preservation manifest records 2,344 untracked files. The previous 2,334-file manifest predates the ten newly supplied source documents/images.
- Care worktree `C:/Projects/aastha-care-edition`: `111a7e78811d740a1956fc6311144d713b1e7f5e`, tracked clean; 346 untracked files recorded without displaying their contents.
- New worktree `C:/Projects/aastha-studio-cut-v2`, branch `codex/aastha-studio-cut-v2`, created at complete sitewide richness `e4243a8`, then fast-forwarded to the five Care commits. This retains every sitewide template and protected prototype, as well as both gallery fixes. No history was rewritten.
- Existing public review SQLite fixture was copied with SQLite's backup API into the new worktree. This is not a production connection. Public review media and generated static clinical renditions were copied without changing source images or records.
- No push, deployment, remote configuration, live database write, default-renderer promotion or private media upload is authorized or performed.

## Baseline evidence and implementation gaps

The preserved exact-SHA Care review reports 296 rollback and 54 enabled tests, 18 targeted axe states with no violations, and mobile LCP median 1.96 seconds. These are historical **Care checkpoint** results, not Studio results. Signature and richness remain separately previewable. All new candidate results must identify the actual tested SHA and dirty status.

| Gap | Ownership / correction |
|---|---|
| Repeated split text/portrait opening | Two real CMS cover experiments under `home/templates/home/studio/homepage.html`; compare desktop/mobile; choose after independent critique. |
| Four generic Care folio destinations | `editorial_studio.py` derives six treatment-linked sheets from live published concern groupings. |
| Repeated skin macros, no new assets | New matched primary-source still lifes and natural details, original SVG controls/diagrams, rights ledger; actual branch/device/environmental portrait gaps remain. |
| Dark gallery heading 1.25:1 | Preserved `a4b2628` correction; Care reports 17.64:1 dark. Re-test Studio and retained renderers. |
| Retained rollback inline caption gold, 1.82:1 | Preserved `111a7e7` theme-owned label token; re-test light/dark. |
| Six inherited `qa_cms_release` findings | Four current-page directory/branch links plus two fee/follow-up-text expectations. Do not restore unverified fees or weaken the audit; compare fresh Studio output with preserved baseline. |
| Flat reading families | New reading contents, active section and reading progress use unchanged published article markup; meaningful family-specific openings. |
| No authentic branch/environmental photos or GLB | Original useful branch diagram/visit checklist and verified hours. No stock premises or invented device. |
| New worktree lacks untracked clinical renditions | Copy existing reviewed renditions, collect static, then sweep all public routes. Missing manifest is a fixture/build defect, not a reason to remove gallery media. |

## Implementation boundaries

All new composition lives in `home/templates/home/studio/`, `home/static/css/studio.css`, `frontend/src/studio*.js` and the read-only Studio template tag. Existing templates remain independently selectable. `STUDIO_LOCAL_REVIEW` and loopback checks guard this candidate; production still defaults to flag off. No models, fields, migrations, revisions, SEO records or clinical paragraphs are changed. Existing appointment controller owns message preparation and request semantics.

Current source snapshots, raw browser evidence, measurements, reference ledger, critique and final exact-source verification belong in `audit-artifacts/aastha-studio-cut-v2-review/`. Development/research raw material and private preservation hashes stay outside the distributable ZIP.
