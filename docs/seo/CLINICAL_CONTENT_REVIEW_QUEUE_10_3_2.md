# Phase 10.3.2 — Visible Content-Change Register & Clinician Review Queue

**Medical Editorial Governance:** Strictly separates **non-clinical operational/navigational improvements** (implemented safely locally) from **proposed new or materially changed medical copy** (held as drafts requiring Dr. Cheena Langer's explicit clinical review — NEVER silently published).

---

## Part A — Non-Clinical Visible Content Changes Implemented Locally (Safe — No Medical Claims Added)

| # | Surface / Template | Original Visible Text | Implemented Replacement / Addition | Keyword & SXO Evidence | Clinical Status |
|---|---|---|---|---|---|
| 1 | Homepage Hero (`scenes/cover.html`) | Eyebrow: `Dermatologist-led skin and hair care in Jammu`; H1: `Skin in context.` | Eyebrow: `Aastha Skin & Dermato-Cosmetic Centre · Jammu`; H1: `Skin in context.` + visible sub-line `Dermatologist & skin clinic in Jammu`; added verified fact line naming Dr. Cheena Langer (`MD Dermatology, Venereology & Leprology`), clickable Karan Nagar / Amphalla & Paloura Chowk links, and ₹500 consultation (10-day follow-up) when policy flag enabled. | `dermatologist jammu` (`2,987` imp, `0.13%` CTR), `skin specialist jammu` (`1,989` imp, `0.35%` CTR), `skin doctor near me with fees` (live autocomplete). | **NON-CLINICAL — IMPLEMENTED** (verified clinic facts only) |
| 2 | Doctor Profile (`doctor.html`) | Label: `Lead Dermatologist · Jammu`; Role: `Dermatologist, laser and hair-transplant specialist.` | Label: `Lead Female Dermatologist · Jammu`; Role: `Consultant dermatologist, laser and hair-transplant specialist consulting at Karan Nagar / Amphalla and Paloura Chowk, Jammu.` | `lady skin specialist in jammu` (`217` imp), `female dermatologist jammu` & `female skin doctor in jammu` (live autocomplete). | **NON-CLINICAL — IMPLEMENTED** |
| 3 | Branch Pages (`location.html`: Karan Nagar & Paloura) | Bare H1 `Karan Nagar` / `Paloura Chowk`; no catchment summary or guaranteed priority-service links | H1: `Karan Nagar Skin Clinic, Jammu` / `Paloura Chowk Skin Clinic, Jammu`; added Dr. Cheena Langer MD attribution, verified nearby catchment neighbourhoods (Amphalla/Gandhi Nagar/Trikuta Nagar/Rehari/NH-44 vs Rupnagar/Janipur/Muthi/Bantalab/Akhnoor Rd), consultation fee & transparent suitability note, and 8 priority treatment guide links. | `dermatologist in karan nagar jammu`, `skin specialist jammu gandhi nagar/rehari/trikuta nagar` (live autocomplete); Karan Nagar `1.68%` vs Paloura `4.53%` CTR gap. | **NON-CLINICAL — IMPLEMENTED** |
| 4 | Main Locations Hub (`location.html` on `/locations/`) | Branch switcher only | Added honest **"Travelling to Jammu for a dermatology consultation"** regional travel guide (Udhampur/Katra/Reasi, Kathua/Samba/Vijaypur, Akhnoor/Bishnah/R.S. Pura, Rajouri/Poonch/Doda/Ramban/Kishtwar — explicitly stating Aastha operates ONLY at its two Jammu clinics) + visible **"Common questions about visiting Aastha in Jammu"** (`FAQPage` JSON-LD parity). | Real GSC regional signals (`udhampur` 47 imp, `akhnoor` 33 imp, `kathua` 6 imp, `kashmir` 16 imp) + live autocomplete (`dermatologist near udhampur/kathua/rajouri jammu and kashmir`). All 19 `/areas/*` routes remain held `404`. | **NON-CLINICAL — IMPLEMENTED** |
| 5 | All 52 Treatment Guides (`reading.html` + `scenes/reading-close.html`) | Clinical paragraphs without Jammu consultation/cost-planning box or curated cluster bar | Added tasteful **"Consultation & treatment planning in Jammu"** operational box (verified ₹500 consultation / 10-day follow-up, Karan Nagar & Paloura hours, transparent explanation that session count & procedure costs depend on in-person diagnosis—zero invented prices!) + curated **6-cluster peer link bar** (`seo_clusters.py`) + direct links to Dr. Cheena Langer & both Jammu clinics. | Live autocomplete repeatedly shows cost/price intent (`laser hair removal jammu cost`, `hydrafacial jammu price`, `prp hair treatment cost in jammu`, `chemical peel cost in jammu`, `tattoo removal jammu price`). Clinical paragraphs in `ExactPageLayout` preserved 100% verbatim. | **NON-CLINICAL — IMPLEMENTED** |
| 6 | E-E-A-T Attribution (`reading.html`) | `Medical reviewer: Dr. Cheena Langer` | Enhanced attribution showing clinical author (when distinct), medical reviewer `Dr. Cheena Langer (MD Dermatology, Venereology & Leprology)`, last-reviewed date, optional Wagtail `supporting_references` list, and editorial policy link. | International E-E-A-T benchmark (Cleveland Clinic, DermNet NZ, NHS). | **NON-CLINICAL — IMPLEMENTED** |

---

## Part B — Proposed Clinical Content Enhancements (CLINICIAN REVIEW REQUIRED — NOT PUBLISHED)

*The following proposed clinical expansions and new Skin Journal articles address high-impression patient intent gaps identified in Phase 10.3.2. None of these medical statements have been published to the live site or templates; they await Dr. Cheena Langer's medical review and approval.*

### 1. Proposed Clinical Additions to Existing High-Impression Treatment Guides
| Target Guide | Current GSC | Proposed Clinical Addition for Dr. Cheena Langer's Review | Status |
|---|---|---|---|
| `/treatments/laser-hair-reduction/` | 799 imp | Add clinician-reviewed section comparing **facial hair (PCOS/hormonal vs coarse)**, **underarms**, and **full-body** session expectations, Fitzpatrick III–V Indian skin safety considerations, and pre-session shaving vs waxing guidance. | **PENDING CLINICIAN REVIEW** |
| `/treatments/mnrf-treatment/` | 1,020 imp (pos 3.83, 0 clicks) | Add clinician-reviewed comparison of **MNRF vs Fractional CO₂ vs Subcision** by scar morphology (rolling, boxcar, ice-pick), realistic redness/downtime window (24–72h typical), and post-procedure sun protection. | **PENDING CLINICIAN REVIEW** |
| `/treatments/hydrafacial-medifacial/` | 1,501 imp | Add clinician-reviewed distinction between **dermatologist-supervised medifacials vs salon facials**, suitability for active acne/rosacea/melasma, and realistic maintenance intervals. | **PENDING CLINICIAN REVIEW** |
| `/treatments/prp-gfc-hair-treatment/` | 1,246 imp | Add clinician-reviewed comparison of **PRP vs GFC** preparation, which hair-loss diagnoses respond (early androgenetic alopecia vs telogen effluvium vs scarring alopecia), and why medical therapy remains foundational. | **PENDING CLINICIAN REVIEW** |
| `/treatments/hair-transplant/` | 432 imp | Add clinician-reviewed overview of **donor-area evaluation**, medical stabilisation before surgery, FUE recovery timeline, and realistic density expectations. | **PENDING CLINICIAN REVIEW** |
| `/treatments/fungal-infection-treatment/` | 312 imp | Add clinician-reviewed warning on **over-the-counter topical steroid combination creams** causing recurrent/steroid-modified tinea incognito in Jammu's summer humidity. | **PENDING CLINICIAN REVIEW** |

### 2. Proposed New Skin Journal Articles (High-Value Gaps — Zero Cannibalisation)
*(All 6 proposed drafts require Dr. Cheena Langer's clinical authorship/approval before creating Wagtail pages; none created yet.)*

1. **Topical Steroid-Cream Misuse & Recurrent Ringworm in Jammu's Summer Climate** — Targets high local medical-dermatology need; links to `/treatments/fungal-infection-treatment/`.
2. **MNRF vs Fractional CO₂ Laser for Acne Scars on Indian Skin: How Dermatologists Decide** — Captures comparison & `mnrf treatment` intent (`454` imp at pos `3.83`); links to `/treatments/mnrf-treatment/`, `/treatments/fractional-co2-laser/`, `/treatments/acne-scar-treatment/`.
3. **Laser Hair Reduction on Indian Skin (Fitzpatrick III–V): Facial vs Body Expectations & Myths** — Captures `laser hair removal jammu` & safety questions; links to `/treatments/laser-hair-reduction/` & `/treatments/white-hair-removal/`.
4. **PRP vs GFC for Hair Fall: When Supportive Procedures Help and When Medical Care Comes First** — Supports #1 hair guide (`1,246` imp); links to `/treatments/prp-gfc-hair-treatment/` & `/treatments/hair-fall-treatment/`.
5. **Dandruff vs Scalp Psoriasis vs Fungal Scalp Infection: How a Dermatologist Tells Them Apart** — Targets zero-click `/treatments/seborrheic-dermatitis-dandruff/` (`213` imp, `0` clicks); links to dandruff, psoriasis & fungal guides.
6. **Melasma (Jhaiya) & Sun Protection in Jammu: Why Fairness Creams Make Pigmentation Worse** — High regional patient relevance; links to `/treatments/melasma-treatment/` & `/treatments/pigmentation-treatment/`.

### 3. Existing Pending Clinical Education Queue (Derma Dew)
- The **11 Derma Dew clinical education modules** remain strictly gated OFF (`AASTHA_ALLOW_UNREVIEWED_EDUCATION=False`) awaiting Dr. Cheena Langer's review at `/admin/clinical-education-review/`.
