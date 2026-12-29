# Phase 10.4 — Read-Only Hosted Staging Infrastructure Readiness Verification

**Verification Mode:** Strictly read-only (zero remote pushes, zero Render deployments, zero production DB connections, zero DNS/GBP changes, zero paid infrastructure provisioning).  
**Target Incremental Monthly Spend:** **`₹0`** (reuses existing Render staging web service + isolated staging Postgres + Cloudflare Workers Free tier).

---

## 1. Confirmed Readiness (Verified Locally & from Repository Configuration)

| Area | Verified Fact | Evidence |
|---|---|---|
| **Runtime & Dependencies** | Python `3.12` (`.python-version`), Node `22.12.0` (`.nvmrc`), Django `6.0.7`, Wagtail `7.4.2`, WhiteNoise `6.12.0`, Gunicorn `26.0.0`, `psycopg[binary]==3.3.4`. | `render.yaml`, `requirements.txt`, `frontend/package.json` |
| **Deterministic Build Speed** | SHA-256 content-hash asset cache (LF-normalized for Windows ↔ Linux Render parity) reuses all 84 visual-cue WebPs (`0.035 s` vs `316.86 s`) and 318 studio renditions (`0.070 s` vs `52.55 s`). | Clean `git archive` builds on final Phase 10.3.2 checkpoint |
| **Artifact Separation** | Default `./build.sh` (`dist-prod-default`) strictly excludes `studio-v4-avatar/`, `studio-v4-contextual/`, `clinical-results/`, `creative-lab/` (`0` files). Staging `./build.sh --staging-bundle` (`dist-staging-bundle`) bundles the 300 contextual WebPs (300 unhashed + 300 WhiteNoise hashed = 600 standard static files) + Derma Dew avatar (`4` files) while still excluding `clinical-results/` and `creative-lab/`. | `phase10_3_1_technical_acceptance.json` + final artifact verification |
| **Migration Chain (`0012`–`0017`)** | Rehearsed cleanly on an isolated copy of `private-preview.sqlite3`: `97/97` Wagtail pages, `181/181` revisions, `75/75` `ExactPageLayout`, `1/1` Doctor, `2/2` Clinics, `1/1` SiteSettings, `2/2` `ClinicSEOProfile`, `1/1` `DoctorSEOProfile`, and custom CMS metadata overrides preserved identically (`allPreserved: true`). | `phase10_3_1_technical_acceptance.json` |
| **Staging Security & Noindex** | Verified under `aastha_cms.settings.production`: Basic Auth (`STAGING_BASIC_AUTH_USER`/`PASSWORD`) returns `401` unauthenticated, `200` authenticated, keeps `/healthz/` `200` for Render health probes; `PUBLIC_SITE_URL=""` forces `meta robots=noindex,nofollow`, `X-Robots-Tag: noindex, nofollow`, and `robots.txt` `Disallow: /`. | `test_phase10_2a_hosted_staging`, `test_seo_regression_suite`, `port 9190` Mode A |
| **Publication & Privacy Gates** | Default OFF in `production.py`: `AASTHA_STUDIO_V4=0`, `AASTHA_STUDIO_V4_PREMIUM_MOTION=0`, `AASTHA_STUDIO_V4_CONTEXTUAL_PHOTOS=0`, `AASTHA_STUDIO_V4_DERMA_DEW=0`, `AASTHA_ALLOW_UNREVIEWED_EDUCATION=0`, `AASTHA_ENABLE_RECEPTION_CAPTURE=0`, `STUDIO_V4_HOLD_CLINICAL_RESULTS=True`, `HOLD_PUBLIC_AREA_ROUTES=True`. | `aastha_cms/settings/production.py` + `port 9190` verification |
| **Rollback Strategy** | Tier 1: Env-var rollback (< 2 min, zero DB rollback). Tier 2: Render previous Deploy ID redeploy (< 5 min, migrations `0012`–`0017` are 100% additive). Tier 3: Isolated Postgres PITR/dump restore (`docs/BACKUP_AND_RECOVERY.md`). | `docs/HOSTED_STAGING_RUNBOOK.md` |

---

## 2. Unverified Live Render Dashboard Items (Owner Verification Required Before Approving Deploy)

Because coding agents hold **no Render dashboard credentials**, the following 8 live infrastructure items remain **UNVERIFIED** and must be confirmed directly by the owner in the Render Dashboard prior to approving any staging deploy:

1. **Exact Staging Service Identity:** Confirm service name (`aastha-editorial-cms-staging`), Service ID, and live URL (`https://aastha-editorial-cms-staging.onrender.com`).
2. **Repository & Branch Configuration:** Confirm repo `p0gchwmp/aastha-skin-centre-cms` and the exact tracked staging branch.
3. **Isolated Staging Database (`DATABASE_URL`):** Confirm staging points to an **isolated staging Postgres**, strictly distinct from production `aastha-cms-db`.
4. **Persistent Media Storage:** Confirm `/var/data/media` disk mount and free capacity on staging.
5. **Disabled Automatic Deployment:** Confirm **Auto-Deploy = Off** so pushes never consume build minutes unintentionally.
6. **Available Monthly Build Minutes:** Confirm sufficient remaining Render build minutes for one manual deploy (~1.5–2.5 min with content-hash caching).
7. **Actual Resource Billing:** Confirm staging plan tier and verify `₹0` unintended paid add-ons.
8. **Backup & Rollback Readiness:** Confirm staging Postgres snapshot/export availability and record the current staging Deploy ID & Git SHA before triggering the deploy.

---

## 3. Exact Staged Deployment Command Sequence (Ready Once Owner Approves)

1. Push approved local checkpoint to the dedicated staging branch (never `main`).
2. Set staging env vars in Render Dashboard (never in Git) per `docs/HOSTED_STAGING_RUNBOOK.md`:
   - `DJANGO_SETTINGS_MODULE=aastha_cms.settings.production`, `PUBLIC_SITE_URL=""`
   - `AASTHA_STUDIO_V4=1`, `AASTHA_STUDIO_V4_PREMIUM_MOTION=1`, `AASTHA_STUDIO_V4_CONTEXTUAL_PHOTOS=1`, `AASTHA_STUDIO_V4_DERMA_DEW=1`
   - `STAGING_BASIC_AUTH_USER` / `STAGING_BASIC_AUTH_PASSWORD`
   - Cloudflare Workers Free Tier token (`DEW_DAILY_NEURON_LIMIT=8500`, `₹0`)
   - Keep `AASTHA_ALLOW_UNREVIEWED_EDUCATION`, `AASTHA_ENABLE_RECEPTION_CAPTURE`, and regional speech vars **UNSET**.
3. Set staging Build Command to `./build.sh --staging-bundle`.
4. Take staging Postgres backup, then run migrations separately via Render Shell / Pre-Deploy:
   ```bash
   python manage.py migrate --plan
   python manage.py migrate --noinput
   python manage.py check --deploy
   ```
5. Run real-device Android/iOS acceptance checklist (`docs/HOSTED_STAGING_RUNBOOK.md`) before ever considering production promotion.
