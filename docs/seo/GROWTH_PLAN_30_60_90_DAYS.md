# Phase 10.3 — Prioritised 30 / 60 / 90-Day Organic & Local Growth Plan

**Objective:** Progressively build top-three visibility for priority Jammu dermatology searches, lift non-branded organic CTR (baseline `0.38%`), grow qualified branch enquiries across Karan Nagar / Amphalla and Paloura Chowk, and earn verified first-party citations in AI answer engines — without fabricated claims, doorway pages, paid link farms, or premature unlocks.

---

## Days 1–30 — Foundation, Staging Signoff & High-CTR Quick Wins

1. **Owner Search Console Query-to-Page Confirmation (2 minutes):** Export filtered Pages rows for exact `dermatologist jammu` and `skin specialist jammu` to confirm landing-page assignment before production cutover.
2. **Hosted Staging Verification & Cutover Approval:** Complete the 8 Render Dashboard verification items (`docs/HOSTED_STAGING_RUNBOOK.md`), run one staging deploy (`./build.sh --staging-bundle`), test on real Android & iOS devices in Jammu (mobile UX, microphone, WhatsApp handoff, Maps links).
3. **Google Business Profile Reconciliation (Owner-Approved Edits):**
   - Update Paloura GBP website URL from `/` → `/locations/paloura/` and set appointment URL → `/book-appointment/`.
   - Confirm walk-in vs appointment-required policy at Paloura and unify GBP + website.
   - Verify Karan Nagar GBP website URL → `/locations/karan-nagar/`, map pin, categories, entrance signboard photos, and resolve 11 AM vs Practo 12 PM consultation-hour mismatch.
4. **Wagtail SEO Profile & Clinical Review Activation:**
   - Populate verified `ClinicSEOProfile` (coordinates, GBP/Practo/Justdial URLs, opening hours) and `DoctorSEOProfile` (verified IADVL/Scholar/ORCID/Practo URLs + optional approved registration number) in Wagtail admin so `seo_support` emits full `geo`, `openingHoursSpecification`, and `sameAs` in JSON-LD.
   - Dr. Cheena Langer reviews the 11 pending clinical education modules at `/admin/clinical-education-review/`.
5. **Upload Baseline GSC CSV into `/admin/website-insights/`:** Establish Day-0 organic baseline inside Wagtail Website Insights.

## Days 31–60 — Local Prominence, Directory Hygiene & Treatment-Cluster Authority

1. **Directory NAP & Hours Alignment:** Align Practo, Justdial (both branches), Apple Business Connect (Apple Maps), Bing Places (feeds Copilot/Bing Maps), and PinkBazaar with exact verified clinic NAP, phone numbers (`97966 76541` / `70066 13362`), and branch URLs.
2. **Ethical Paloura & Karan Nagar Review Momentum:** Deploy optional post-visit Google review QR codes at both reception desks (especially Paloura: `57` reviews vs `527` at Karan Nagar) without incentives or gating; upload authentic entrance, reception, and consultation room photos.
3. **Clinical References & Depth on Top-Impression Treatment Guides:** Add peer-reviewed clinical guidelines (IADVL / AAD / BAD / PubMed) via the new `supporting_references` CMS field on Aastha's highest-impression guides:
   - `/treatments/hydrafacial-medifacial/` (`1,501` imp)
   - `/treatments/prp-gfc-hair-treatment/` (`1,246` imp)
   - `/treatments/mnrf-treatment/` (`1,020` imp, pos `3.83`)
   - `/treatments/laser-hair-reduction/` (`799` imp)
   - `/treatments/laser-tattoo-removal/` (`662` imp)
   - `/treatments/hair-fall-treatment/` (`599` imp)
   - `/treatments/paediatric-dermatology/` (`475` imp)
   - `/treatments/hair-transplant/` (`432` imp)
4. **First 28-Day Post-Launch Measurement Check:** Compare equal 28-day windows separately for:
   - Web organic CTR & clicks on `dermatologist jammu`, `skin specialist jammu`, `laser hair removal jammu`, `mnrf treatment`, `hydra facial jammu`.
   - Google Maps calls, directions, and website clicks separately for Karan Nagar and Paloura.
   - Real-user Mobile Core Web Vitals (CrUX / Search Console) once live traffic populates field data.

## Days 61–90 — Regional J&K Reach, AI Citation Growth & Quarterly Governance

1. **Repeatable 20-Prompt AI Answer Audit:** Run the 20-prompt benchmark (`docs/seo/AEO_GEO_AIO_AND_EEAT_10_3EF.md`) across Google AI Overviews, ChatGPT Search, Gemini, Perplexity, and Copilot; log citations and expand genuine visible FAQs where factual gaps appear.
2. **Regional J&K Authority & Legitimate Mentions:** Publish 2–4 clinician-authored Skin Journal guides targeting high-demand seasonal/regional topics (e.g., Jammu summer fungal infections & steroid-cream misuse, winter eczema/dandruff, Indian-skin melasma/sunscreen reality, laser hair removal safety on Fitzpatrick III–V skin) — reviewed by Dr. Cheena Langer before publication.
3. **Evaluate Regional Pages With Real Data (Strict Non-Doorway Gate):** Review 60-day GSC regional impressions (`udhampur`, `akhnoor`, `kathua`, `samba`, `katra`, `rajouri`) to decide whether the `/locations/` J&K travel hub suffices or if 1–2 genuinely unique, clinician-reviewed regional patient guides merit owner-approved publication (keeping held `/areas/*` routes `404` otherwise).
4. **90-Day Executive Review & Regression Gate:** Run `python tools/audit_seo_release_routes.py` + `manage.py test home.test_seo_regression_suite` + `python eval_lab/run_eval_lab.py` before every release, and compare 90-day Search Console & GBP exports against the Dec 2026 baseline (`52,344` imp / `707` clicks / `1.35%` CTR; Karan Nagar `725` calls / `657` directions; Paloura `41` calls / `85` directions).
