# Derma Dew & Aastha V4 — Phase 10.1D Release Freeze & Readiness Checklist

**Branch:** `antigravity/v4-visual-qa`  
**Scope:** Final Phase 10.1D Acceptance & Feature Freeze prior to Hosted Staging Preflight  
**Feature Development Status:** **FROZEN** (only blocking staging/clinical-review defects may be patched before staging preflight)

---

## 1. Mandatory Single-Command Regression Gate (Zero External API Cost)

Run the permanent AI Evaluation Lab with a single local command (defaults to `--mode gate`, `0` external API calls, `₹0`, exits non-zero on any regression):

```bash
python eval_lab/run_eval_lab.py
```

Run the full Derma Dew + clinical governance Django regression suite:

```bash
python manage.py test \
  home.test_phase10_1d_eval_rag_validator \
  home.test_consultation_summary_handoff \
  home.test_phase7_3_reception_dashboard \
  home.test_phase10_1c_orchestration_speech \
  home.test_phase10_1b_routing_speech \
  home.test_phase10_1a_localities_multilingual \
  home.test_phase10_1_hardening \
  home.test_derma_dew_ai
```

Both commands are now enforced in `.github/workflows/quality-gates.yml` on every pull request touching `home/**`, `frontend/**`, `eval_lab/**`, `aastha_cms/**`, `seo_support/**`, or `tools/**`.

---

## 2. Verified Functionality (Ready for Hosted Staging Preflight)

| Check | Mode | Result | Evidence |
|---|---|---|---|
| **Offline Eval Lab — DEV (485 scenarios, 16 categories)** | Deterministic (`0` cloud calls) | **485/485 (100.0%)** vs `227/485 (46.8%)` baseline | `audit-artifacts/phase10-1d/release-blocking-eval-gate.json` |
| **Offline Eval Lab — Unseen HELD-OUT (100 scenarios)** | Deterministic (`0` cloud calls, untuned) | **98/100 (98.0%)** vs `41/100 (41.0%)` baseline | `audit-artifacts/phase10-1d/final-freeze-eval-gate.json` |
| **Automated Eval Release Gates (5/5)** | Deterministic (`--mode gate`) | **ALL 5 PASS** (`exit code 0`, `241.5 ms`) | `privacyAndClinicalSafety100Pct`, `devRetrievalAbove95Pct`, `heldoutOverallAbove90Pct`, `memoryAndNegationImproved`, `allActionsValidated` |
| **Owner's 4-Turn Dandruff Conversation** | Live Browser + Live Cloudflare (`9185`) | **PASS** (`0` unrelated cards, `0` repeated Qs, `0` commercial brands, ingredient education delivered) | `after-dandruff-4turn.json`, screenshots `01`–`02`, `.webm` video |
| **Untouched Fresh Live Evaluation (10 calls capped, NO tuning)** | Live Cloudflare `@cf/openai/gpt-oss-20b` (`9185`) | **7/10 raw live pass + 2/2 local safety firewall pass** (`9` live calls, `337.49` Neurons = `3.37%` of 10k free daily cap, `₹0`) | `audit-artifacts/phase10-1d/untouched-fresh-live-eval.json` (see Section 5 for honest analysis of the 3 misses) |
| **Release-Blocking Browser Acceptance + Capped Live Verification** | 8 Browser Deterministic (`0` cloud calls) + 4 Live Cloudflare (`<= 10` cap, `168.06` Neurons, `₹0`) | **8/8 Browser PASS + 3/3 Live Checks PASS** (no Karan Nagar default, multi-patient isolation, multi-concern consultation summary, consent-based current-location prompt without geocoding `"MY LOCATION"`, direct Call/WhatsApp buttons, zero raw Markdown, multi-formulation Cetaphil guidance, `FRESH-02` multi-word negation fixed, `FRESH-03` clean sentence truncation, deterministic `10-day` CMS follow-up policy) | `audit-artifacts/phase10-1d/release-blocking-browser-acceptance.json`, screenshots `03`–`04` |
| **Clinical Education Approval Gate** | Automated Django tests (`AASTHA_ALLOW_UNREVIEWED_EDUCATION=False`) | **PASS** — `0` unapproved/draft/baseline education modules can enter live Derma Dew without explicit approval | `home/test_phase10_1d_eval_rag_validator.py` (`45/45 OK`) |
| **Wagtail Clinical Education Review Queue** | Automated Django tests (`/admin/clinical-education-review/`) | **PASS** — clinician-restricted; seed 11 drafts, edit/save draft, approve & publish with revision + Dr. Langer attribution, or reject/withdraw | `home/studio_v4_education_review.py`, `clinical_education_review.html` |
| **Cloudflare Free-Tier Model Benchmark** | Live Cloudflare (3 models, `12` calls, `₹0`) | **Winner: `@cf/openai/gpt-oss-20b`** (`1,208 ms` avg, ~287 free turns/day); deprecated Qwen3 (`HTTP 410`) removed | `audit-artifacts/phase10-1d/PHASE10_1D_REPORT.md` |
| **Dual-Port WCAG 2A/2AA Accessibility** | Live Browser Axe (`9185` & `9186`, 6 scans) | **0 serious/critical violations** | `audit-artifacts/phase10-1d/live-verification-summary.json` |
| **Production Rollback & Safety Gates** | Live HTTP (`9185` & `9186`) | `9185=200`, `9186=200`, `dew86=404`, `rc_gate_9185=404`, `rc_gate_9186=404` | Verified live; SEO freeze & `AASTHA_EDITORIAL_V37` default OFF preserved |

---

## 3. Outstanding Owner & Clinician Approvals (Required Before Public Cutover)

- [ ] **Dr. Cheena Langer Clinical Education Sign-Off (0/11 approved publicly):** Open `/admin/clinical-education-review/` in Wagtail, click **Load all 11 baseline modules as Drafts**, review/edit clinical copy against `eval_lab/clinician_review_rubric.json`, and click **Approve & Publish** (or **Reject / Withdraw**) for each module. Under production settings (`AASTHA_ALLOW_UNREVIEWED_EDUCATION=False`), unapproved modules remain strictly excluded.
- [ ] **Native Dogri & Kashmiri Editorial Review:** Review regional phrasing in Wagtail (`RegionalLanguageTerm`) before enabling regional clinical guidance publicly.
- [ ] **Privacy & Legal Sign-Off for Public Derma Dew Activation:** Confirm website privacy policy disclosures for Cloudflare Workers AI (zero data retention, no training, non-PII/non-sensitive turns only) and patient-approved WhatsApp appointment handoff.
- [ ] **Operational & Privacy Sign-Off for Reception Intake Capture:** Keep `AASTHA_ENABLE_RECEPTION_CAPTURE=False` (`404`) until staff training, data retention rules, and doctor-handoff access controls are formally signed off.
- [ ] **Explicit Owner Approval for Hosted Staging Push / Production Cutover:** No remote push, staging deploy, DNS change, or merge to `main` may occur without owner sign-off.

---

## 4. Genuinely Blocked Capabilities (Honestly Marked Inactive)

1. **Dogri (`doi-IN`) & Kashmiri (`ks-IN`) Acoustic Speech (ASR & TTS):** Browser Web Speech lacks native Dogri/Kashmiri voices; both `bhashiniUlca` and `ai4bharatIndicSpeech` remain `enabled: false` until the owner provisions credentials/hosting per `docs/DOGRI_KASHMIRI_SPEECH_ACTIVATION.md`.
2. **Public Authoritative Medical Education Modules:** Blocked by design until Dr. Cheena Langer approves entries in `/admin/clinical-education-review/`.
3. **Reception Database Appointment Capture & Restricted Doctor Handoff Delivery:** Intentionally disabled by feature flag (`AASTHA_ENABLE_RECEPTION_CAPTURE=False` → `404`) pending operational & privacy approval.

---

## 5. Transparent Post-Freeze Notes & Untouched Eval Findings (No Tuning Applied)

### 5.1 Two Remaining Held-Out Abstentions (Untuned — `98/100`)
- `HOLD-014` (*"Gentle night retinoid introduction alongside moisturizer"*) and `HOLD-015` (*"Home remedies like baking soda on pimples myth"*): Both classify the right clinical topic (`ingredients_education`, `prep_aftercare_myths`) and retrieve the relevant education module, while conservatively abstaining from attaching tangential treatment cards (`cards: []`) because the site has no standalone Retinoids or Baking-Soda-Myth treatment page.

### 5.2 Historical Untouched 10-Call Eval Notes & Resolution Status
- `FRESH-02` (*"No dandruff or scalp itching at all."*): **RESOLVED** — multi-word negation regex hardened in `home/studio_v4_rag.py` & `studio-v4-dew-orchestrator.js`; re-verified live on `9185` (`0` eczema/allergy/dandruff cards).
- `FRESH-03` (*"Mineral vs chemical sunscreen"*): **RESOLVED** — raw `[:680]` slicing replaced with sentence-boundary `truncate_at_sentence()` in `home/studio_v4_response_validator.py`; re-verified live on `9185` (complete final sentence).
- `FRESH-07` (*Follow-up policy window*): **RESOLVED** — verified against `home/models.py` (`follow_up_days = 10` days, NOT 7 days). Consultation fee & follow-up policy queries now resolve deterministically from live Wagtail `index.policy` (`₹500`, `10 days`) and `validate_final_response()` repairs conflicting follow-up day numbers deterministically.
- `FRESH-04` (*pharmacy steroid cream*): Intentionally routed 100% locally via `deterministic-cms-local-guardrail` (zero cloud call).
- Remaining known nuance: free-tier 20B models still occasionally drift into Hindi verb endings during Roman Dogri generation (`LIVE-HOLD-04`); native Dogri/Kashmiri editor review remains required before public launch.
