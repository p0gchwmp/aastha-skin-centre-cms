# Phase 10.4B — Private Hosted Staff Review, Feedback & Zero-Cost Staging Deployment Guide

- **Target Service:** `aastha-editorial-cms-staging` (`srv-dakne8id0e5s73a2g010`)
- **Hosted Review URL:** `https://aastha-editorial-cms-staging.onrender.com/`
- **Repository:** `p0gchwmp/aastha-skin-centre-cms`
- **Plan & Region:** Render Free · Singapore (`₹0` incremental spend)
- **Approved Base Checkpoint:** `cff3ae85f0c9f2ea39e60ef9d719455d1bc205e3` + Phase 10.4B Staff Review commit

---

## 1. Zero-Additional-Cost Architecture (Sanitised Disposable Staging DB)

Because no isolated active staging Postgres database is confirmed on the Render Free tier (and Free Postgres instances expire while paid Postgres adds `$7+/mo`), Phase 10.4B introduces a **100% sanitised, disposable SQLite staging mode** (`AASTHA_DISPOSABLE_STAGING_DB=1`):

- **Zero Production Touch:** Never connects to `aastha-cms-db` or reads any production patient record, admin user, or credential.
- **Reproducible Content Build (`prepare_disposable_staging_db`):** Seeds exclusively from committed `seed_data/v28-content.json`, `seed_data/exact-pages.json.gz.b64`, official clinic facts (`sync_public_clinic_facts --publish-studio-v4-policy`), and the approved genuine Dr. Cheena Langer portrait (`seed_data/approved_media/dr-cheena-langer-approved.webp`).
- **Verified Zero-PII Attestation:** Every build verifies `0` admin user accounts, `0` appointment requests, `0` clinical handoffs, all `77` public release routes `200`, all `19` held `/areas/*` routes `404`, and unreviewed clinical education strictly unpublished.
- **Instant Cold Starts on Render Free:** `./build.sh --staff-review-bundle` pre-builds the sanitised DB into `var/staff-review/disposable-staging.sqlite3`, and `tools/start_staff_review.sh` copies it into `/tmp/aastha-staff-review.sqlite3` in `< 0.1s` on container boot.
- **When a Real Persistent Postgres IS Needed Later:** For Phase 10.5 CMS-editing QA (where staff test Wagtail admin edits across restarts), either attach an isolated staging Postgres or test CMS editing locally before production cutover.

---

## 2. Private Review Security & Communication Safeguards

1. **Fail-Closed HTTP Basic Auth Before Every Protected Route & Asset:**
   - `StagingAccessRestrictionMiddleware` runs at `MIDDLEWARE[1]` — **before** `WhiteNoiseMiddleware`, URL routing, `/media/`, `/assets/`, `/__derma-dew/*`, and `/__staff-review/*`.
   - If `AASTHA_STAFF_REVIEW_MODE=1` and `STAGING_BASIC_AUTH_USER` / `STAGING_BASIC_AUTH_PASSWORD` are unset, the server fails closed with `503` (except `/healthz/`).
2. **Search-Engine Isolation:**
   - `AASTHA_STAFF_REVIEW_MODE=1` forces `PUBLIC_SITE_URL=""`, `site_is_public=False`, `X-Robots-Tag: noindex, nofollow`, `<meta name="robots" content="noindex,nofollow">`, and `robots.txt` `Disallow: /`.
3. **Admin Lock for Ordinary Reviewers:**
   - `AASTHA_STAFF_REVIEW_LOCK_ADMIN` defaults ON in staff-review mode, returning `403 Forbidden` for `/admin/*` and `/django-admin/*` and hiding the Wagtail userbar.
4. **Intercepted Outbound Communications:**
   - Server-side forces `AASTHA_ENABLE_RECEPTION_CAPTURE=False` (`/__appointment-request/submit/` returns `404`).
   - Client-side intercepts all `tel:`, `wa.me`, `whatsapp.com`, and `AasthaAppointmentCore` booking submissions and opens a **Private Review Communication Preview Modal** showing the exact prepared message without sending live WhatsApp messages or phone calls to clinic reception.
5. **Unchanged Publication Gates:**
   - All `19` held `/areas/*` routes stay `404`; clinical result galleries stay `404`; unreviewed Derma Dew education modules stay unpublished.

---

## 3. Staging-Only "Suggest an improvement" Staff Feedback System

- **Zero Production Footprint:** Rendered only when `AASTHA_STAFF_REVIEW_MODE=1` or `AASTHA_STAFF_REVIEW_FEEDBACK=1` (`0` bytes in production HTML; `/__staff-review/feedback/` returns `404` in production).
- **Auto-Captured Context:** Page URL, page title, device/viewport summary (e.g. `iPhone (390×844)`), and release SHA.
- **Categories & Track Separation:**
  - `Medical information correction` → automatically tagged **Medical Content Approval** (requires Dr. Cheena Langer's sign-off).
  - `Content correction`, `Design & formatting`, `Missing service or information`, `Technical error` → tagged **Design, Content & Technical**.
- **Zero-Loss Persistence on Disposable Free Hosting:**
  - Every submission runs assistive client + server pattern-based PII screening (which is a **safety net only, not a guarantee of anonymity** — human reviewers must still never enter patient names, phone numbers, clinical photos, or private medical details) and generates a **Copyable Markdown Feedback Report** plus a **Downloadable `.json` Record** (`aastha-staff-feedback-v1`).
  - **Persistent Feedback Requirement:** Because the free staging environment uses disposable storage that resets on container restart, **permanent feedback requires reviewers to copy or download the report and share it with the clinic coordinator**. The owner then uploads/pastes those `.json` files into the permanent Wagtail **Staff Feedback Register** (`/admin/staff-feedback-register/`) with statuses **`New` → `Under Review` → `Approved` → `Fixed` → `Rejected`**.

## 3.1 Existing Staging State & Rollback Record (Captured Before Any Deploy)
- **Target Service:** `aastha-editorial-cms-staging` (`srv-dakne8id0e5s73a2g010`)
- **Existing Staging Branch SHA (`origin/concept/editorial-production-v37`):** `0633c6d86c656035aec5e7ea13e62ed9e2b17dba` (preserved untouched)
- **Production Branch SHA (`origin/main`):** `a62c76343c26c7b10de4d26a20f65d83daf3a270` (strictly read-only & untouched)
- **Observed Live Pre-Deploy State:** `https://aastha-editorial-cms-staging.onrender.com/healthz/` returned `HTTP 429` (`x-render-routing: hibernate-rate-limited`) from earlier failed/hibernated builds.
- **Rollback Procedure:**
  1. **Instant Rollback (< 2 min):** In Render Dashboard → `aastha-editorial-cms-staging` → switch Branch back to `concept/editorial-production-v37` (`0633c6d86c656035aec5e7ea13e62ed9e2b17dba`) or click **Rollback to this deploy** on the previous Deploy ID, restore previous Build/Start commands, and unset `AASTHA_STAFF_REVIEW_*` env vars.
  2. **Zero Database Side Effects:** Because `AASTHA_DISPOSABLE_STAGING_DB=1` uses only an isolated container-local `/tmp/aastha-staff-review.sqlite3` database, rollback leaves zero PostgreSQL or production database state to clean up.

---

## 4. Mandatory 5-Point Owner Confirmation Checklist (BEFORE Any Remote Push or Deploy)

Do **not** push or trigger a Render deploy until all 5 items below are confirmed:

1. **Available Render Build Minutes:** Confirm Render Dashboard → Billing / Usage has sufficient free build minutes remaining (expected build time ~1.5–2.5 min with SHA-256 asset caching; earlier deploys failed due to exhausted minutes).
2. **Disable Auto-Deploy First:** Confirm `aastha-editorial-cms-staging` → Settings → **Auto-Deploy = Off** before any branch update or push.
3. **Zero Additional Spending:** Confirm `aastha-editorial-cms-staging` remains on **Free** plan with **no** paid Postgres or disk add-ons provisioned (`₹0` spend).
4. **Isolated & Sanitised Staging Data:** Confirm `DATABASE_URL` is **removed/unset** on `aastha-editorial-cms-staging` (never pointing to production `aastha-cms-db`) and `AASTHA_DISPOSABLE_STAGING_DB=1` is set.
5. **Working Private Auth & Rollback Readiness:** Confirm strong `STAGING_BASIC_AUTH_USER` + `STAGING_BASIC_AUTH_PASSWORD` are set in Render Environment Variables and record the previous staging Deploy ID / branch (`concept/editorial-production-v37`) for instant rollback.

---

## 5. Exact Render Staging Configuration (Once Owner Approves)

- **Branch:** Dedicated reviewed staff-review branch pushed from this verified local checkpoint (never `main`).
- **Auto-Deploy:** `Off` (manual deploy only).
- **Build Command:** `./build.sh --staff-review-bundle`
- **Start Command:** `bash tools/start_staff_review.sh`
- **Health Check Path:** `/healthz/`
- **Environment Variables (Render Secret Env Vars Only — Never Commit):**
  ```dotenv
  DJANGO_SETTINGS_MODULE=aastha_cms.settings.production
  SECRET_KEY=<generate-strong-staging-only-secret>
  PUBLIC_SITE_URL=
  CANONICAL_REDIRECT_HOSTS=

  # Zero-cost sanitised disposable SQLite staging DB (ensure DATABASE_URL is UNSET)
  AASTHA_DISPOSABLE_STAGING_DB=1
  AASTHA_DISPOSABLE_DB_PATH=/tmp/aastha-staff-review.sqlite3
  MEDIA_ROOT=/tmp/aastha-staff-review-media

  # Approved V4 Studio visual experience
  AASTHA_STUDIO_V4=1
  AASTHA_STUDIO_V4_PREMIUM_MOTION=1
  AASTHA_STUDIO_V4_CONTEXTUAL_PHOTOS=1
  AASTHA_STUDIO_V4_DERMA_DEW=1

  # Private Staff Review protections & feedback tool
  AASTHA_STAFF_REVIEW_MODE=1
  AASTHA_STAFF_REVIEW_FEEDBACK=1
  AASTHA_STAFF_REVIEW_LOCK_ADMIN=1
  AASTHA_STAFF_REVIEW_INTERCEPT_COMMS=1
  STAGING_BASIC_AUTH_USER=<staff-review-username>
  STAGING_BASIC_AUTH_PASSWORD=<strong-staff-review-password>

  # Optional Cloudflare Workers Free Tier (INR 0, 10k Neurons/day cap)
  CLOUDFLARE_ACCOUNT_ID=<account-id>
  CLOUDFLARE_API_TOKEN=<restricted-workers-ai-token>
  DEW_CF_MODEL=@cf/openai/gpt-oss-20b
  DEW_DAILY_REQUEST_LIMIT=250
  DEW_DAILY_TOKEN_LIMIT=180000
  DEW_DAILY_NEURON_LIMIT=8500
  DEW_ENABLE_GROQ=0
  DEW_ENABLE_OPENROUTER=0
  ```

---

## 6. Staff Access Instructions (Ready to Share Once Live)

> **Aastha V4 — Private Clinic Staff Review**
> - **URL:** `https://aastha-editorial-cms-staging.onrender.com/`
> - **Sign-in:** Enter the private staff username and password shared separately by the clinic coordinator (your browser will prompt once per session).
> - **Note on Render Free sleep:** If the link hasn't been opened for 15 minutes, the first load may take ~30–45 seconds to wake up.
> - **Testing safety:** Outbound **Call** and **WhatsApp** buttons are safely simulated on this preview — you can test booking forms and Derma Dew freely without sending real messages to reception.
> - **Sharing feedback:** Tap **Suggest an improvement** in the dark top bar on any page, fill in your note (never enter patient names, phone numbers, or clinical photos), tap **Copy feedback report**, and paste it into the clinic review group. Medical wording corrections are automatically routed to Dr. Cheena Langer's approval track.

---

## 7. Optional Secured Tailscale Fallback (If Render Build Minutes Are Exhausted)

If Render build minutes are currently unavailable, clinic staff devices enrolled in your private Tailscale network can review the exact same secured build with `₹0` cloud usage and zero public port exposure:

1. In PowerShell on the local host:
   ```powershell
   $env:STAGING_BASIC_AUTH_USER = "aastha-staff"
   $env:STAGING_BASIC_AUTH_PASSWORD = "<strong-password>"
   .\tools\run_tailscale_private_review.ps1
   ```
2. In a second PowerShell window, serve strictly inside the private Tailnet over HTTPS (**never** `tailscale funnel`):
   ```powershell
   tailscale serve --bg --https=8443 http://127.0.0.1:9188
   ```
   Staff inside the Tailnet open `https://laptop-55gkug0g.tail6d9d54.ts.net:8443/` with the Basic Auth username/password.
3. When finished, turn off only that handler without touching any other Tailscale apps:
   ```powershell
   tailscale serve --https=8443 off
   ```
