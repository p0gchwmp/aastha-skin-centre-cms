# V4 release path

## Renderer and media contract

| Configuration | Presentation | Media |
|---|---|---|
| Production settings, both flags unset or 0 | Existing legacy renderer and legacy selector | The release artifact omits clinical results, artwork studies, and Derma Dew. The clinical result hold also applies to legacy HTML and direct static requests. |
| `AASTHA_STUDIO_V4=1`, Derma Dew unset or 0 | Normal V4 with cinematic collection, six-specialty Atlas, procedural Folio, Reading Room, directories and booking | Approved existing portrait. Typographic plates take the place of private Atlas, collection and exhibition images. The private exhibition panorama is omitted. |
| Explicit loopback review settings | Existing private review compositions and separate per-study controls | Files remain in their private stores and are served only under the existing review checks. Reconstruct using the historical private fixture instructions and media evidence. |
| V4 ON, separately approved Derma Dew ON | V4 booking with Derma Dew | Requires an explicitly built character artifact and runtime `AASTHA_STUDIO_V4_DERMA_DEW=1`. Both flags are required to serve the character. |
| V4 changed back to 0 | Legacy renderer restored on the same artifact and database | Release holds persist. Revert the runtime flag and restart the process. |

Production does not read review switches from query parameters. Keep private settings modules, artwork originals and the lab outside the deployed artifact and media root. The artifact metadata sidecar belongs outside the served static directory. Two archived public crawls report HTTP 404 for the 19 held area routes. The fixture serves them as 200 with noindex and excludes them from the sitemap and internal search. Preserve the observed public 404 behavior in a future cutover unless the owner explicitly approves a different status. The publication disposition remains an owner decision and the current route behavior is unchanged.

## Build and record

From a committed source checkpoint, run `./build.sh` with declared Python and Node runtimes. The cross-platform equivalent is `python tools/build_release_artifact.py`. Use `--static-root <new-path>` for a separate artifact directory. An existing target is refused so stale files cannot become part of a new artifact. The default target is `staticfiles/`, with `staticfiles.release.json` beside it.

The builder exports committed source to a temporary directory, installs the declared Python and locked npm dependencies, generates approved visual cue and V4 screen assets, validates the exact page snapshots, compiles JS and collects a compressed manifest. Asset collection uses a dummy database backend and removes the runtime DB and Django secret from the child environment. The record includes the source SHA, full file hashes, artifact and manifest digests, version references and commands. Compare the entire artifact to this record before promotion. Ordinary builds exclude Derma Dew. The optional `--include-derma-dew` build switch is for a separately approved artifact.

Runtime configuration includes `DJANGO_SETTINGS_MODULE`, `SECRET_KEY`, `DATABASE_URL`, `MEDIA_ROOT`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`, `PUBLIC_SITE_URL` and the two activation flags. Do not reuse loopback-only overrides on hosting.

## Explicit PostgreSQL operator steps

1. Select the authorized runtime settings and set `AASTHA_RELEASE_ENVIRONMENT`. Match the intended environment and configured host, port and database name using `--environment <label> --target <host:port/db>` on every command. The `local` label requires a literal loopback address.
2. Run `python manage.py release_database plan --environment <label> --target <host:port/db>`. Confirm the database identity and inspect each pending migration. Use the returned `planSha256` only for this reviewed plan.
3. For a populated target, quiesce writes and obtain a paired database and media backup with isolated restore evidence as described in `docs/BACKUP_AND_RECOVERY.md`. Provide a local JSON record with `environment`, `target`, `writesQuiesced: true`, `capturedAt`, `databaseBackup`, `mediaBackup` and `restoreEvidence`. The command validates the record's identity and required fields. An operator must independently verify the evidence and the actual restore.
4. Apply via `python manage.py release_database apply --environment <label> --target <host:port/db> --confirm apply:<label>:<host:port/db> --plan-sha <sha> --backup-record <record.json>`. A deliberately new, empty schema may instead use `--fresh-database`. The command verifies that no migrations are pending after applying.
5. Run `python manage.py release_database verify --environment <label> --target <host:port/db>` again from the intended runtime environment.
6. **First install only.** After separately verifying the migration result, use `python manage.py release_database initialize --environment <label> --target <host:port/db> --confirm initialize:<label>:<host:port/db>` to import the starter CMS. The action checks for the untouched Wagtail seed and empty content and media. A restored fixture or existing CMS skips this step.

Clinic facts, admin bootstrap, medical text, physician records, schedules, publication dates and image associations each require an explicit operator or editor decision outside the artifact and migration workflows. In particular, `sync_public_clinic_facts` and `bootstrap_admin` are separate management commands. Routine builds and migrations do not call them.

## Rollback and remaining gates

Set `AASTHA_STUDIO_V4=0`, leave Derma Dew OFF, restart the same artifact and check health, canonical, booking and representative clinical routes. Preserve the static manifest, exact source, CMS revisions and original associations for that check. Artifact rollback and paired database/media restore use separate operator procedures.

E01 and E03 source changes are available for the new local rehearsal. See the review package for checks on the exact source. E02, E04, E05 and C01–C09 retain their previous dispositions. Hosted configuration, paired production backups and restore, final visual approval, clinical clearance and commercial rights require their own evidence.
