# Paired recovery and protected staging prerequisites

20 November 2026

## E04 · Pair the database and the media tree

Resolve E02 first. Confirm the intended source services, PostgreSQL version, effective media mount, operator access, available disk space and a clinic-controlled destination. Use the [backup and recovery runbook](../BACKUP_AND_RECOVERY.md) and record expected recovery time, retention and the recovery operator.

1. Agree a quiet window and quiesce CMS edits, uploads, jobs and any other writers that affect the pair, including forms that persist data. A logical PostgreSQL export has a consistent database snapshot. An independently timed media copy can mismatch that snapshot. Capture both within the same approved quiet window and record their times and pair identifier before resuming writes. If the window cannot be enforced, agree a different coordinated snapshot procedure first.
2. Prefer a managed logical export if the verified database plan supports it. Using matching PostgreSQL client tools from a trusted operator computer is an alternative only with separately authorized direct access. Keep credentials out of command history and exported notes. Record format, size, hash and success of the archive contents listing. Render PITR creates a separate database and does not coordinate the media disk. [PostgreSQL recovery](https://render.com/docs/postgresql-backups)
3. Capture the verified media mount using the named operator's approved access to the existing web service. Check headroom before creating a temporary archive. Transfer its manifest and checksum with the archive to encrypted clinic-controlled offsite storage and verify the copy. Render disk snapshots cover the entire disk and run on their own schedule. They complement the portable archive. [Persistent disks](https://render.com/docs/disks) · [Shell access](https://render.com/docs/ssh)
4. Restore into a verified empty, isolated PostgreSQL target and empty media path with limited operator access. Disable public ingress, indexing, analytics and outbound messaging. The original production data and media stay in the clinic's recovery environment. Use sanitized fixtures for ordinary staging.
5. Verify archive integrity and compare aggregate record counts and hashes, Wagtail revisions, original image associations, original media hashes and presence, migration state, admin access and representative page/status checks. Record timing and exceptions. Share aggregate verification only, outside of raw records, media and credentials. A migration rehearsal on the restored copy has a separate reviewed plan.

| Recovery action | Expected effect |
|---|---|
| Renderer rollback | Turn V4 OFF on the same artifact to select the legacy renderer. The route and media holds still apply. |
| Artifact rollback | Select a retained verified deploy compatible with the current schema. Review which settings the host reuses. The database and persistent disk remain at their current state. [Render rollbacks](https://render.com/docs/rollbacks) |
| Paired DB/media restore | Recover the matching pair on isolated infrastructure. Re-pointing production traffic or consumers requires a separate decision. |

### Exact owner authorization to complete after E02

> Authorize **[named clinic operator]** during **[date, time and maximum write pause]** to capture one matching backup of **[verified production PostgreSQL service and web service media mount]**. Use **[Render logical export or separately approved direct DB access from a named host]** and **[approved read-only media capture method and access]**. Transfer the pair only to **[named encrypted clinic-controlled storage]**. Restore only into **[named empty isolated PostgreSQL destination and media path]** with outbound communications and public ingress disabled. Record aggregate verification, recovery timing and exceptions. The maximum incremental spend is **[amount and currency]** and the retention and disposal policy is **[policy]**. Pause if the pair cannot be captured consistently or any different access, outage window or spend is required. This authorizes the specified capture and isolated restore only. Live restoration, DNS, deployment, hosted provisioning and production data edits require separate approval.

Existing clinic-owned recovery infrastructure can avoid an additional Render instance. Verify actual storage, data transfer and operator needs after E02. A hosted recovery instance or temporary shell can be billable and needs a separate cap. [Render pricing](https://render.com/pricing)

## E05 · Reuse the existing stage if verified

Confirm through E02 whether the existing stage has sufficient capacity, a separately controlled database and media root, an approved operator pathway, available build minutes and distinct credentials. Require an access gate in addition to noindex, a sanitized fixture, disabled outbound messaging, no production alias, and V4 and Derma Dew initially OFF. The stage authorization should name the exact SHA, service and branch, permitted branch update and deploy action, build count, budget and review window. Verify an artifact-only build, the separately approved migration workflow if needed, OFF → ON → OFF, all held paths, sitemap/search/booking and media gates, and performance on that hosted artifact.

The account-specific cost is unverified. As a conditional published-rate example, an entry paid web instance at $7/month, entry paid Postgres compute at $6/month and a 1 GB media disk would start around **$13.25/month plus applicable Postgres storage**. Budget up to **$14.75/month** if all 5 GB in the example are billed at $0.30/GB. Workspace plan fees, taxes, bandwidth, pipeline overage and any larger compute or storage are extra. Free web service constraints exclude persistent disks and shell, both needed for this disk-backed rehearsal. Compare reuse against a dashboard quote and an explicit cap before requesting any spend. [Render pricing](https://render.com/pricing) · [Render compute examples](https://render.com/articles/best-netlify-alternatives-in-2026) · [Free tier](https://render.com/docs/free)
