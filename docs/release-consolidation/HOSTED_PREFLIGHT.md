# Hosted preflight and held-route protection

20 November 2026 · Branch `codex/aastha-v4-completion`

Accepted artifact baseline `10dcebad57bcbd0e00e0cdb3430f2963af6e3652`

## Evidence and access

All 19 exact HTTPS URLs at `www.aasthaskincentre.in` returned a direct HTTP 404. The check used one GET per URL and recorded the first response without following redirects. These results match the two archived public crawls. They establish the route status at the public origin. The account service identity, running revision, and health remain unverified.

The existing Render connection returned `UNAUTHORIZED` with a reauthentication requirement when listing workspaces. **E02 is blocked at account authentication.** Hosted inspection stopped at workspace discovery. Reconnect the existing integration or provide redacted dashboard evidence to establish the effective configuration. Account IDs and secret values are unnecessary for the exported report.

## Compatibility matrix

| Item | Repository or platform evidence | Effective account check still needed |
|---|---|---|
| Services, source, region and plan | `render.yaml` declares a Python Starter service named `aastha-skin-centre-cms` in Singapore. The historical handoff names a separate CMS staging URL and the `concept/editorial-production-v37` branch. The Blueprint does not pin a deployment branch. | Identify the actual production and staging services, repository, branch, deployed SHA, plan, region and configured application root. Verify current health and recent deploy successes or failures. |
| Artifact build and Git | Proposed `./build.sh` builds committed source using `git rev-parse`, `git status` and `git archive HEAD` in a temporary tree. Render documents Git availability for native runtimes. [Native runtimes](https://render.com/docs/native-runtimes) | Verify usable .git metadata and object store, the expected root, clean static destination, retained artifact and sidecar. A Git binary and `RENDER_GIT_COMMIT` alone cannot establish a usable source archive. |
| Python, Node and dependencies | Repo `.python-version` is `3.12`. Python direct dependencies are pinned. Frontend uses `npm ci` with its lockfile and Vite requires Node 20.19.x or 22.12+. The accepted local artifact used Python 3.14.6 and Node 24.19.0. [Language support](https://render.com/docs/language-support) | Verify effective Python, Node, npm, runtime overrides and Linux dependency compatibility. Verify resolved versions during a separately authorized staging build. |
| Static and media | WhiteNoise serves the compressed manifest. The baseline artifact excludes held clinical photos and private artwork. The Blueprint declares a 1 GB disk mounted at `/var/data/media`. [Persistent disks](https://render.com/docs/disks) | Confirm clean output, managed manifest availability after start, attached disk, actual mount, permissions, headroom, `MEDIA_ROOT` and original-media eligibility. |
| Database and operator access | Repo Blueprint declares `aastha-cms-db`, Basic 256 MB and 5 GB configured in Singapore. The guarded workflow separates `release_database plan/apply/verify`. This patch adds no migrations. Shell/pre-deploy access depends on the plan and operator privileges. [Shell access](https://render.com/docs/ssh) · [Deploy steps](https://render.com/docs/deploys) | Verify actual DB attachment, major version, plan, schema/migration state and permitted operator path. Establish evidence of planned migrations before authorizing execution. An ephemeral or pre-deploy instance must not be assumed to have the service's media disk. |
| Startup and health | Repo starts Gunicorn WSGI on `$PORT`, defaulting to one worker. Blueprint specifies `/healthz/`. The handler checks DB reachability and reports source identity when configured. | Confirm effective build, pre-deploy and start commands, health-check path, actual running health and failure categories. Verify every routine command chain excludes `initialize_cms`, `sync_public_clinic_facts` and `bootstrap_admin`. |
| Domains, proxy and origin | Fresh public 404s were served over HTTPS. Production settings trust `X-Forwarded-Proto: https` and derive the public origin from `PUBLIC_SITE_URL`. | Confirm attached domains, certificate and redirect behavior, forwarded-protocol trust and Wagtail Site hostname. Verify stage has an access gate and noindex, with a distinct origin. |
| Flags and configuration names | Repo defaults `AASTHA_STUDIO_V4` and `AASTHA_STUDIO_V4_DERMA_DEW` OFF independently. The Blueprint declares `DJANGO_SETTINGS_MODULE`, `DATABASE_URL`, `SECRET_KEY`, `MEDIA_ROOT` and manual deployment. Other keys to inspect include `PUBLIC_SITE_URL`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`, `CANONICAL_REDIRECT_HOSTS`, `PYTHON_VERSION` and `NODE_VERSION`. | Check presence and safe configured state for each key and all rollout settings. No effective account configuration, auto-deploy or Blueprint auto-sync state was retrieved. |
| Backup and usage | Platform documents paid logical exports, PITR and plan-based pipeline limits. [Postgres recovery](https://render.com/docs/postgresql-backups) · [Build pipeline](https://render.com/docs/build-pipeline) | Confirm account recovery window, export entitlement, disk snapshots, pipeline balance, recent build-minute constraints and spending cap. |

## Held-route contract

The production settings guard the exact `/areas/` hub and its 18 confirmed children in both renderers. They return the selected renderer's genuine 404 with `X-Robots-Tag: noindex, nofollow` and `Cache-Control: no-store` before canonical or Wagtail redirects. The check includes slash variants that Wagtail routes equivalently. Public review queries confer no access.

The release hold is independent of the area seed taxonomy. New locality routes follow ordinary Wagtail rules. The exact held set is excluded from sitemap, search and the legacy automated locality links even if an editor changes discoverability fields. Wagtail admin routes and explicitly enabled loopback cinematic review still have access to the data. No CMS state or migration changes are part of this patch.

The paired backup and protected staging decisions are documented in [Recovery and staging prerequisites](RECOVERY_AND_STAGING.md).
