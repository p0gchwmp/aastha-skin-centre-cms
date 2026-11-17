# Local rehearsal and evidence scope

## Isolation

New PostgreSQL data directory: `audit-artifacts/release-consolidation-2026-11-18/pgdata`, bound only to `127.0.0.1:56518`. Dedicated synthetic user and database `aastha_studio_v4_stage`. No production URL/credential was used; the runner removes inherited database/public-origin values and supplies local-only settings. Existing activation runtime binaries were reused, but its database and worktree were untouched.

Only the existing sanitized public SQLite fixture was read. Export excludes users, sessions, form submissions, logs, documents, tokens, private attachments and search indexes. The fixture has 97 Page rows (root plus 96 published routes), 181 revisions, one approved portrait, ten articles, 52 treatment guides and 75 exact layouts. Permission defaults come from migrations rather than being transported between engines. ContentType identities are compared by natural key; timestamps are compared as UTC instants with full microsecond precision.

Approved portrait and existing eight renditions were copied with source hashes. No private generated artwork masters or patient-result media were copied into the PostgreSQL fixture. Fresh static collection excludes clinical-results images and keeps Derma OFF. This is a sanitized rendering test, not certification of every historical legacy media file.

## Confirmed defect and correction

Initial fixture attempts revealed importer ordering and migrated permission conflicts; these were QA setup issues, corrected without changing application content. Standard Django JSON datetime encoding also truncates microseconds, so the local exporter uses a full-precision encoder instead of weakening preservation checks.

A separate genuine application issue was demonstrated: Doctor and ClinicLocation post-save hooks ignored Django's `raw` fixture-loading signal and produced three extra profile revisions during import. `home/signals.py` now returns early only for `raw=True`. The original attempt database is preserved under `aastha_pre_guard_rehearsal`. A second empty database was migrated and the full-precision fixture loaded after the fix: all exported content/revision fingerprints match exactly. No source fixture data was reset or altered.

The two new receiver tests verify raw restoration has no profile side effects and normal saves still dispatch to the existing automation. The existing four `EntityPageAutomationTests` exercise real draft creation, linked draft updates and inactive records. Raw import fidelity is also checked against the fresh PostgreSQL fixture, rather than relying solely on mocked tests.

## Focused checks

`tools/run_studio_v4_local_rehearsal.py` orchestrates isolated commands; `tools/rehearse_studio_v4_release.py` performs content and renderer assertions. Run these only in the documented existing workspace with its sanitized fixture and local portable runtime. These are not production deployment commands.

- V4 OFF → ON → OFF with v37 independently OFF; final legacy HTML matches initial HTML.
- Booking/consent and missing-page status in all three modes.
- ₹500 fee and included same-concern follow-up within ten days, unchanged stored facts.
- All 19 held area pages remain noindex and absent from sitemap and internal search results; existing 77-release/19-held coverage is reused rather than re-audited.
- Search noindex; local robots disallow; local canonical; invalid host rejected; protected artwork/lab endpoints return 404; queries cannot activate an OFF renderer.
- Derma OFF excludes its imagery. Explicit ON is a **template-selector-only** test using unhashed URL resolution because the fresh OFF artifact intentionally lacks its media manifest entries. No Derma image is served or cleared; this is not an enabled-build deployment test.
- All exported CMS values, original image associations and revisions remain identical before/after rendering. Derived image-cache renditions are excluded from content fingerprinting and separately distinguished from originals.
- Four missing/unsafe target configurations fail closed before database use.
- Browser booking run on emulated 390px touch, reduced motion: unchecked consent opens zero drafts; one valid consented submission prepares exactly one intercepted WhatsApp draft, with noopener/noreferrer. No external WhatsApp navigation, sending or appointment creation occurs; no names, phone values or message text are retained in evidence. No console/page errors or failed requests in this focused run.

Preferred private preview on port 9023 uses a **copy** of the sanitized SQLite fixture. PostgreSQL release-default preview is port 9021. The difference is deliberate and documented: the latter does not activate private cinematic/Atlas/Folio review flags. Selected artwork is still private; rejected G1/G2/H1/D placements are absent from the review index.

## Recovery and limitations

No local PostgreSQL backup archive or paired hosted media backup was found in the two relevant artifact trees. The embedded package provides initdb/pg_ctl/postgres but no pg_dump/pg_restore. Therefore the full custom-dump recovery runbook has **not** been executed and production recovery is **UNVERIFIED**. The successful empty PostgreSQL migration plus sanitized fixture/media reconstruction is synthetic fixture evidence only. Do not equate it with restoring a production backup or snapshot.

Production TLS, proxy/cookie behavior, hosted resource limits, current service configuration, actual database migrations and storage mounts were not accessed. Local HTTP retains the stage's production-derived cookie settings; this browser check is a client-side message draft, not an authenticated server form submission. Windows development serving is not Linux/Gunicorn certification.

Existing source-bound performance/accessibility results are reused because accepted frontend code/assets did not change. No new Lighthouse campaign, artwork generation, visual redesign or SEO audit was run. Native toolbar zoom, physical handset operation, actual screen-reader sessions, public indexing and search rankings remain unverified.

The small ZIP is an offline evidence index with resized copies of existing screenshots, original screenshot hashes, reports and an exact source patch. It excludes databases, private artwork masters, credentials, runtime binaries and source attachments. Offline links and file hashes are verified after extraction. Running the full application still requires the existing repository, dependencies and isolated fixture.
