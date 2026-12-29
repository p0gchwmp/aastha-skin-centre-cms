# Aastha V4 — Hosted Staging Deployment, Verification & Rollback Runbook (Phase 10.2A)

**Target Staging Service:** `aastha-editorial-cms-staging` (`*.onrender.com`, `noindex, nofollow`)  
**Production Service (DO NOT TOUCH):** `aastha-skin-centre-cms` (`https://www.aasthaskincentre.in/`, `main`)  
**Incremental Monthly Cost:** `₹0` (reuses existing Render staging service + Cloudflare Workers Free tier)

---

## 1. Confirmed vs Unverified Infrastructure Inventory (Honest Audit)

### Confirmed from Repository & Local Production-Like Verification
- **Application Runtime:** Python `3.12` (`.python-version`), Node `22.12.0` (`.nvmrc`), Django `6.0.7`, Wagtail `7.4.2`, WhiteNoise `6.12.0`, Gunicorn `26.0.0`, `psycopg[binary]==3.3.4`.
- **Blueprint Configuration (`render.yaml`):** Production web service `aastha-skin-centre-cms` (`starter`, Singapore, `autoDeployTrigger: "off"`, 1 GB disk `/var/data/media`, Gunicorn `--workers ${WEB_CONCURRENCY:-1} --max-requests 500 --timeout 120`, health check `/healthz/`) and Postgres `aastha-cms-db` (`basic-256mb`, 5 GB, Singapore).
- **Clean Artifact Build (`tools/build_release_artifact.py`):**
  - Default production build (`./build.sh`) **excludes** `studio-v4-avatar/`, `studio-v4-contextual/`, `clinical-results/`, `creative-lab/`, and `creative-lab-glass/`.
  - Hosted staging build (`./build.sh --staging-bundle`) cleanly bundles the 300 contextual WebP photos (`12.51 MB` from `tools/studio_v4_contextual_static/`), Derma Dew character assets (`44.8 KB` from `tools/studio_v4_character_static/`), Vite frontend bundles (`studio-v4.js`, `studio-v4-premium.js`), and WhiteNoise hashed static manifest — **with zero reliance on `audit-artifacts/` or local Windows paths**.
- **Database Migrations (`home.0011`–`0016`):** Verified 100% additive on an isolated copy of the real sanitized CMS fixture (`97/97` Wagtail pages, `181/181` revisions, `75/75` `ExactPageLayout`, `1/1` Doctor, `2/2` Clinics, `1/1` SiteSettings preserved identically).
- **SEO Freeze:** `0` files modified in `seo_support/` relative to staging (`concept/editorial-production-v37`).
- **Default Fail-Closed Production Safeguards:** Confirmed in memory under `aastha_cms.settings.production`: `STUDIO_V4_RELEASE=False`, `STUDIO_V4_PREMIUM_MOTION=False`, `STUDIO_V4_CONTEXTUAL_PHOTOS=False`, `STUDIO_V4_DERMA_DEW=False`, `AASTHA_ALLOW_UNREVIEWED_EDUCATION=False`, `AASTHA_ENABLE_RECEPTION_CAPTURE=False`, `STUDIO_V4_HOLD_CLINICAL_RESULTS=True`, `HOLD_PUBLIC_AREA_ROUTES=True`, `PUBLIC_SITE_URL=""`.

### Unverified Live Dashboard Items (Require Owner Login to Render Dashboard)
Because coding agents do not hold Render dashboard credentials, the owner must verify these 8 live items directly in the Render Dashboard before approving the single staging deploy:

1. **Exact Staging Service Identity:** Open Render Dashboard → verify `aastha-editorial-cms-staging` exists and record its exact URL (`https://aastha-editorial-cms-staging.onrender.com`) and Service ID.
2. **Repository & Branch Configuration:** Settings → confirm repository is `p0gchwmp/aastha-skin-centre-cms` and record its tracked branch (`concept/editorial-production-v37` or dedicated staging branch).
3. **Isolated Staging Database:** Environment → inspect `DATABASE_URL` and confirm its hostname/database name is **strictly different** from production `aastha-cms-db` (never connect staging to the writable production database!).
4. **Persistent Media Storage:** Disks → confirm whether staging has its own media disk mounted at `/var/data/media` (and check free space; current static + contextual assets total ~27 MB).
5. **Disabled Automatic Deployment:** Settings → confirm **Auto-Deploy** is set to **No / Off** so exploratory pushes never burn Render build minutes.
6. **Available Monthly Build Minutes:** Billing / Usage → confirm sufficient remaining Render build minutes for one planned deploy (~3–5 minutes for Python + Node 22 + Vite build).
7. **Actual Resource Billing:** Billing → confirm `aastha-editorial-cms-staging` plan tier and verify zero unintended paid add-ons are enabled.
8. **Backup & Rollback Readiness:** Open staging Postgres → **Recovery** (confirm export/snapshot available) and record current staging Deploy ID & Git SHA before deploying.

---

## 2. Hosted Staging Configuration (Environment Variables & Build Command)

### Build & Start Commands (Staging Service Only)
- **Build Command:** `./build.sh --staging-bundle` (includes `studio-v4-avatar/` + `studio-v4-contextual/` + locked Vite bundles; keeps `clinical-results/` and `creative-lab/` excluded; verifies Node 22 + Python 3.12).
- **Start Command:** Keep `render.yaml` Gunicorn command (`gunicorn aastha_cms.wsgi:application --bind 0.0.0.0:$PORT --workers ${WEB_CONCURRENCY:-1} --timeout 120 --max-requests 500 --max-requests-jitter 50`).
- **Database Migration Command (Run Separately — NEVER inside `build.sh`):**
  ```bash
  # Run via Render Shell or Pre-Deploy Command AFTER staging DB backup:
  python manage.py migrate --plan
  python manage.py migrate --noinput
  python manage.py check --deploy
  ```

### Required Staging Environment Variables (Set in Render Secret Env Vars Only — Never in Git)
```dotenv
DJANGO_SETTINGS_MODULE=aastha_cms.settings.production
SECRET_KEY=<staging-unique-random-secret>
DATABASE_URL=<isolated-staging-postgres-url>
MEDIA_ROOT=/var/data/media
PUBLIC_SITE_URL=
CANONICAL_REDIRECT_HOSTS=

# Explicit Hosted V4 Staging Switches (all default OFF in production.py)
AASTHA_STUDIO_V4=1
AASTHA_STUDIO_V4_PREMIUM_MOTION=1
AASTHA_STUDIO_V4_CONTEXTUAL_PHOTOS=1
AASTHA_STUDIO_V4_DERMA_DEW=1

# Optional Staging Access Gate (keeps /healthz/ open for Render probes)
STAGING_BASIC_AUTH_USER=<staging-reviewer-user>
STAGING_BASIC_AUTH_PASSWORD=<strong-staging-password>

# Cloudflare Workers AI Free Tier (INR 0, 10k Neurons/day hard cap)
CLOUDFLARE_ACCOUNT_ID=<account-id>
CLOUDFLARE_API_TOKEN=<restricted-workers-ai-token>
DEW_CF_MODEL=@cf/openai/gpt-oss-20b
DEW_DAILY_REQUEST_LIMIT=250
DEW_DAILY_TOKEN_LIMIT=180000
DEW_DAILY_NEURON_LIMIT=8500
DEW_ENABLE_GROQ=0
DEW_ENABLE_OPENROUTER=0
```

**Kept Strictly OFF / Unset on Staging & Production:**
- `AASTHA_ALLOW_UNREVIEWED_EDUCATION` (unset → `False`; Dr. Cheena Langer approves entries individually at `/admin/clinical-education-review/`).
- `AASTHA_ENABLE_RECEPTION_CAPTURE` (unset → `False`; `/__appointment-request/submit/` returns `404`).
- `BHASHINI_*` and `INDIC_SPEECH_*` (unset → honestly reported as inactive at `/__derma-dew/speech/capabilities/`).

---

## 3. Tiered Rollback Runbook

1. **Instant Feature-Flag Rollback (< 2 minutes, zero DB rollback):**
   - Disable Derma Dew only: `AASTHA_STUDIO_V4_DERMA_DEW=0` → restart (`/__derma-dew/*` → `404`).
   - Disable Contextual Photos only: `AASTHA_STUDIO_V4_CONTEXTUAL_PHOTOS=0` → restart (`/assets/images/studio-v4-contextual/*` → `404`).
   - Disable Premium Motion only: `AASTHA_STUDIO_V4_PREMIUM_MOTION=0` → restart.
   - Full V4 Frontend Rollback: `AASTHA_STUDIO_V4=0` and `AASTHA_EDITORIAL_V37=0` → restart (legacy frontend restores immediately).
2. **Code Rollback (< 5 minutes):** Redeploy previously recorded Render Deploy ID / Git SHA. Because `home.0011`–`0016` are purely additive, rolling back code does not require dropping tables.
3. **Database / Media Restore (Independent Data Incident Only):** Follow `docs/BACKUP_AND_RECOVERY.md` — restore PITR or `.dump` into a **new isolated Postgres instance**, validate, then swap `DATABASE_URL`. Never restore over a live database in place.
