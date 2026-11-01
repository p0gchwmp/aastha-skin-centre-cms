# Complete flagship — local review and restart

The owner's 1 November flagship/resume directives authorize all ten chapters.
`codex/aastha-flagship-homepage` preserves V5.1 `a67ae55` and all older source.
The prototype requires the v37 flag, root path, loopback host and DEBUG or the
explicit local review setting. Neither public-host requests nor a production
query string activate it. Production's feature flag default remains unchanged.

## Restart the isolated preview

Use the repository's existing virtual environment, from the repository root:

```powershell
npm --prefix frontend run build
.venv/Scripts/python.exe tools/generate_responsive_clinical_images.py
$env:DJANGO_SETTINGS_MODULE='tools.flagship_review_settings'
$env:AASTHA_EDITORIAL_V37='1'
.venv/Scripts/python.exe manage.py collectstatic --noinput
.venv/Scripts/python.exe tools/serve_flagship_review.py --port 8011
```

This uses only the disposable public-fixture SQLite/media runtime established by
`tools.v5_review_settings`; it never imports local secrets/settings. A fresh
machine must prepare the existing sanitized review fixture first. The standard
visual-cue build (`tools/build_visual_cue_assets.py`) is also required if those
existing assets are absent. Do not point this server at production data.

`tools.flagship_review_storage` maps six pre-existing, nonexistent decorative
Direction1/2 names to the corresponding approved illustrations for this local
strict-manifest review only. Missing clinical derivatives were a local omitted
build step, now generated normally. Manifest strictness remains enabled; no
archived prototype template was rewritten to hide failures.

Open `http://127.0.0.1:8011/?prototype=flagship`; the baseline `/`, `?prototype=v5-1`,
`v5`, `v4`, `v3`, `living-skin`, `direction1` and `direction2` remain accessible.

## Final evidence and portable package

```powershell
node tools/capture_flagship.cjs --record
node tools/capture_flagship_visuals.cjs
node tools/measure_flagship.cjs
& tools/measure_flagship_lighthouse.ps1
.venv/Scripts/python.exe tools/export_flagship_content_inventory.py
.venv/Scripts/python.exe tools/build_flagship_review.py
.venv/Scripts/python.exe -m http.server 8012 --bind 127.0.0.1 --directory audit-artifacts/flagship-review
```

Run measurements sequentially without simultaneous browser/CPU-heavy jobs.
Captures eagerly decode images for evidence only; shipped lazy-loading remains.
The builder refuses incomplete browser evidence or missing exact-SHA test results.
Test commands/outcomes appear in `flagship-tests-legacy.log`, `flagship-tests-v37.log`
and `technical-verification.json`. The review contains screenshots, six recordings,
comparisons, design/motion critique, source inventory, licences, performance and
source patch. ZIP allowlisting excludes runtime databases, runtime media, duplicate
recording directories and unrelated temporary artifacts. Checksums and ZIP CRC are
verified. Review files are generated artifacts, not a production deployment.

## Remaining owner inputs

Approve the complete creative direction and three licensed, clearly illustrative
macro-photo sources. Supply authentic branch/environment/consultation photography
and a fuller verified physician CV if the monograph should expand. Confirm final
public medical wording and branch details before any promotion. No ratings,
patient results, synthetic clinical photography, awards or experience counts were
invented. The booking action opens a request; reception confirms availability.

Any production promotion remains subject to the original deployment safeguards:
separate staging review, all release gates, backups/rollback and explicit approval.
Local lab LCP, Event Timing and frame statistics do not establish field INP or
production readiness. No Git push, Render deploy, DNS, billing or data changes
are authorized by this completed local-review task.
