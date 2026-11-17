# Local release consolidation — 18 November 2026

Baseline: `1c5b333b9393b473e0ce9a7cd6dd14aabbb02e28`, branch `codex/aastha-v4-completion`.
Activation: `8c847e476896f5d3d3a91bacc218dea89e3a04ce`, branch `omnirush/studio-v4-activation`.
Both worktrees had no tracked modifications at inspection. Existing untracked evidence is preserved; full status snapshots stay outside the small handoff package.

## Compatibility

The activation checkpoint is the exact merge base and an ancestor of completion. Completion is 35 commits ahead, activation zero commits ahead. There are 332 changed paths, but no differences under `home/migrations` or `seo_support/migrations`. No merge or cherry-pick is necessary or performed.

| Contract | Source evidence | Finding |
|---|---|---|
| Production V4 selector | `aastha_cms/settings/production.py`; `home/complete_preview.py` | `AASTHA_STUDIO_V4=1` selects V4 independently of the old v37 switch. Default OFF. |
| Character selector | same settings; `home/templatetags/studio_v4_creative.py` | `AASTHA_STUDIO_V4_DERMA_DEW=1` is separate and default OFF; its static directory is added only when explicitly enabled. Rights remain uncleared. |
| Completion production difference | activation-to-completion diff of `production.py` | Added `StudioV4ClinicalAssetHoldMiddleware`; existing selectors are inherited. |
| Private preferred visuals | `home/studio_v4_cinematic.py:enabled`; `home/templatetags/studio_v4_cinematic.py:v5_cinematic,v6_atlas,v7_folio`; `tools/studio_v4_cinematic_settings.py`, `studio_v4_atlas_settings.py`, `studio_v4_folio_settings.py` | Cinematic scenes, six-composition Atlas and Folio require separate review settings and a loopback host. The normal V4 production flag alone does not reproduce the preferred private experience. |
| Private selected artwork | `tools/studio_v4_selected_articles_settings.py` and its imports; private media handlers | Separate default-off flags and loopback checks remain. E2/F2 creative selection grants no publication rights. G1/G2/H1 remain archived and unselected. |
| Migration compatibility | no migration-path differences between checkpoints | No activation-side migration is missing. Actual hosted applied migration history remains unverified. |

**Concrete remaining integration gap:** define a public-safe composition and interaction contract for the accepted cinematic homepage, Atlas and Folio without exposing held images or removing host protections. This task deliberately does not reinterpret review flags as production switches. Native V4 Reading Room, secondary pages and technical corrections are inherited; this is not equivalent to preferred-design publication readiness.

## Repository-only deployment preflight

No Render account, production endpoint, database, credentials or environment was accessed during this task. The following is checked-in intent, not effective hosted state.

| Item | Repository intent / remaining requirement |
|---|---|
| Service and branch | `render.yaml`: `aastha-skin-centre-cms`, Singapore, Python. No explicit repository or branch in the blueprint. Both `main` and Render-watched staging remain untouched. Confirm effective service/repository/branch before any hosted action. |
| Build | `./build.sh`. It installs dependencies, generates assets, collects static, migrates, runs `initialize_cms`, `sync_public_clinic_facts`, audits and admin bootstrap. It is **not** a read-only verification command. Initialization and schedule synchronization can alter CMS facts; do not run against a populated production/review database as a routine preview step. |
| Start | Gunicorn `aastha_cms.wsgi:application`, port supplied by environment, workers default 1, timeout 120, request recycling. Linux/Gunicorn behavior has not been certified by this Windows rehearsal. |
| Migrations | Fresh isolated PostgreSQL migration is rehearsed separately. Before hosted promotion: inspect actual applied migration history, review the exact plan, take verified paired backups, and separate migrations from content-initialization side effects. |
| Database | Blueprint declares managed PostgreSQL. No effective connection identity, current engine/version, applied migrations or backup coverage is verified here. |
| Persistent media | Blueprint disk `/var/data/media`, `MEDIA_ROOT` there. Verify runtime mount, capacity, permissions, backup coverage and restore access before promotion. Local portrait fixture is not full hosted media. |
| Site and canonical origin | Wagtail Site hostname and `PUBLIC_SITE_URL`/derived `PUBLIC_SITE_HOST` must agree with the intended public HTTPS origin. They are not established by a branch name or blueprint. Local stage explicitly clears public origin; unexpected hosts are rejected. |
| HTTPS and proxy | `production.py`: SSL redirect, trusted forwarded HTTPS header, HSTS one year (no preload/subdomains), secure session/CSRF cookies, nosniff and same-origin frames. Effective proxy trust and redirect behavior require authorized hosted testing. Local HTTP override is solely for loopback. |
| Allowed hosts / CSRF | Production defaults include canonical domains and onrender hosts; CSRF origins include canonical domains and onrender wildcard. Review effective values and minimize to intended environments during separately authorized configuration work. Never copy local HTTP exceptions to hosting. |
| Static and media | WhiteNoise compressed manifest; clinical asset hold before WhiteNoise; Django media routes; private artwork handlers. Fresh default-off artifact must exclude Derma assets and held generated imagery. Reusing stale static output is unsafe. Local sanitized collection excludes clinical-results media. |
| Health | `/healthz/` performs `SELECT 1`, returns no-store and release identity when configured. Set/check the intended source SHA; health alone is not content/media recovery evidence. |
| Indexing | `home/views.py:_is_public_request`: non-debug, non-onrender host must match PUBLIC_SITE_HOST. Local and Render aliases get disallow/noindex. Prior source-bound SEO evidence covers 77 release routes, 19 held areas, 76 indexable sitemap URLs. Do not authorize public indexing implicitly. |
| Flags | V4 and Derma independently default OFF. Private visual/media flags remain separate, not public configuration instructions. Legacy renderer rollback remains available. |
| Rollback | Flip V4 OFF and keep Derma OFF; verify health, canonical, booking and content. This switches rendering, **not** data, schema or files. Keep a known-good source/static artifact plus paired verified DB/media backup; do not describe a flag as database rollback. |
| Backups | `docs/BACKUP_AND_RECOVERY.md` requires custom-format PostgreSQL dump/list/hash and paired media archive/manifest/hash, isolated empty-target restore, encrypted offsite copy. No production backup was accessed. Embedded local runtime lacks `pg_dump`/`pg_restore`; full runbook execution and production recovery remain unverified. |
| Runtime | This session reports Python 3.14.6, Node 24.19.0 and portable PostgreSQL 18 binaries. These do not certify hosted Python, Node, PostgreSQL, Linux or resource limits. Existing build/CI/runtime declarations require operator reconciliation before hosting. |

The only application correction is a `raw=True` guard on Doctor and ClinicLocation post-save receivers in `home/signals.py`. A fixture import previously triggered profile synchronization and created three extra revisions. Raw restoration now leaves those hooks inactive; normal editor saves keep their existing behavior. Focused receiver and existing profile-automation tests cover this correction. No production setting, migration, CMS clinical value, image association, route, SEO metadata or frontend dependency was changed.
