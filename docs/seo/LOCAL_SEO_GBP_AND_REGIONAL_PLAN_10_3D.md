# Phase 10.3D — Local SEO, Google Business Profile & Regional J&K Expansion Plan

**Scope:** Karan Nagar / Amphalla branch, Paloura Chowk branch, external healthcare directories, and Jammu & Kashmir regional patient discovery.  
**Governance:** Zero external profile modifications executed. Every GBP and directory change below is prepared as an exact, review-ready edit specification awaiting explicit owner approval. All 19 held `/areas/*` routes remain `404` and excluded from `/sitemap.xml`.

---

## 1. Branch-by-Branch Google Business Profile (GBP) Audit & Exact Proposed Edits

### A. Paloura Chowk Branch (Verified GBP Data: 23 Nov–20 Dec 2026)
- **Baseline:** `1,456` views (`1,240` Search / `216` Maps), `85` direction requests, `41` call clicks, `2` website clicks, `57` reviews (`5.0★`), Primary Category `Dermatologist`, Secondary Categories `Skin care clinic`, `Tattoo-Removal Service`, `Pediatric dermatologist`, `Laser hair removal service`, `Hair transplantation clinic`, `30` services.
- **Exact Proposed GBP Edits (Awaiting Owner Approval):**
  1. **Website URL:** Change `https://www.aasthaskincentre.in/` → **`https://www.aasthaskincentre.in/locations/paloura/`** *(already passed Google validation in Dec; sends Maps visitors directly to Paloura address, hours, directions & booking)*.
  2. **Appointment Link:** Set to `https://www.aasthaskincentre.in/book-appointment/`.
  3. **Walk-In vs Appointment-Required Attribute:** Reconcile mismatch — GBP currently marks `Appointment required`, while branch webpage states walk-ins are accepted with priority for confirmed appointments. **Owner confirmation required** on actual policy for ordinary consultations vs scheduled procedures; align both GBP and webpage identically.
  4. **Hours Clarification:** Distinguish clinic opening hours (`10:00 AM–8:00 PM`) from Dr. Cheena Langer's consultation hours (`6:00 PM–8:00 PM`, same-day confirmation recommended) in the GBP description and Q&A.
  5. **Photos & Review Growth (Ethical):** Upload authentic Paloura clinic exterior/signboard, entrance landmark, reception desk, and consultation room photos; provide an optional post-visit QR/Google review link at reception to steadily close the review-volume gap (`57` vs local Maps competitors at `457–741`) without incentives or gating.

### B. Karan Nagar / Amphalla Branch (Verified GBP Export: 20 Sep–18 Dec 2026)
- **Baseline:** `31,022` profile views (`28,497` Search / `2,525` Maps), `725` call-button taps, `657` directions requests, `65` website clicks, `527` reviews (`4.8★` in Dec 21 screenshot — higher than every listing above it in that snapshot!).
- **Exact Proposed GBP Verification & Edits (Owner Check in Business Profile Manager):**
  1. **Website URL:** Verify and set to **`https://www.aasthaskincentre.in/locations/karan-nagar/`**.
  2. **Appointment URL:** Set to `https://www.aasthaskincentre.in/book-appointment/`.
  3. **Primary & Secondary Categories:** Confirm `Dermatologist` (primary) + `Skin care clinic`, `Laser hair removal service`, `Pediatric dermatologist`, `Hair transplantation clinic`, `Tattoo-Removal Service` (matching only services actually provided at Karan Nagar).
  4. **Hours Reconciliation:** Confirm exact current doctor slot (`11:00 AM–3:00 PM` on website vs `12:00 PM` shown on Practo) and clinic hours (`10:00 AM–8:00 PM`), then unify across Website, GBP, Practo, and Justdial.
  5. **Map Pin, Address & Entrance Photo:** Confirm exact pin on `Lane 2, Karan Nagar, Amphalla Chowk, Jammu 180005`, add clear street-view signboard/entrance photo (matching Cosmoweave's arrival clarity), and check for duplicate/unclaimed legacy listings.

---

## 2. External Directory NAP & Consistency Reconciliation Sheet (No External Edits Applied)

| Platform | Observed Issue | Exact Proposed Correction |
|---|---|---|
| **Google Business Profile (Paloura)** | Links to `/`, marks "Appointment required" | Update website → `/locations/paloura/`; align walk-in/appointment attribute after owner confirmation |
| **Google Business Profile (Karan Nagar)** | Full settings uninspected via Windsor free slot | Verify website → `/locations/karan-nagar/`, categories, pin, hours, entrance photos |
| **Practo (Karan Nagar)** | Shows `12:00 PM` consultation start (website says `11:00 AM`) | Confirm real schedule once; update Practo clinic timings, website link & MD Dermatology credentials |
| **Justdial (Karan Nagar & Paloura)** | Category listing active; verify both branches | Verify exact NAP, phone numbers (`97966 76541` / `70066 13362`), hours, and branch URLs |
| **Apple Business Connect (Apple Maps)** | Unverified coverage for iOS patients | Claim/verify both Karan Nagar & Paloura pins with exact NAP, branch URLs, and clinic hours |
| **Bing Places for Business** | Feeds Microsoft Copilot & Bing Maps | Import verified GBP listings for both branches once GBP URLs and hours are finalized |
| **PinkBazaar (`pinkbazaar.in`)** | Legacy listing links to Facebook with mismatched hours | Request listing update or canonical NAP correction to `www.aasthaskincentre.in/locations/karan-nagar/` |

---

## 3. Honest Jammu & Kashmir Regional Expansion Strategy (Zero Doorway Pages)

Real Search Console queries show genuine patient searches originating across J&K (`udhampur`: 47 imp, `akhnoor`: 33 imp, `kathua`: 6 imp, `kashmir`: 16 imp, `srinagar`: 4 imp, plus `gandhi nagar`, `talab tillo`, `paloura`, `karan nagar`, `amphalla`).

- **Implemented Safely in Phase 10.3D (`home/templates/home/studio_v4/location.html`):**
  - Added a substantive, honest **"Travelling to Jammu for a dermatology consultation"** section directly on `/locations/` covering patients visiting from **Udhampur, Katra & Reasi**, **Kathua, Samba & Vijaypur**, **Akhnoor, Bishnah & R.S. Pura**, and **Rajouri, Poonch, Doda, Ramban & Kishtwar**.
  - Explicitly states that Aastha operates **only** at its two verified Jammu clinics (never misrepresenting local presence in other towns), guides branch choice by approach corridor (NH-44 → Karan Nagar / Amphalla; Akhnoor Road / Bantalab / Rupnagar → Paloura Chowk), and advises confirming same-day timings before travel.
  - Added natural local-catchment orientation copy on `/locations/karan-nagar/` and `/locations/paloura/`.
- **Held Routes Strictly Preserved:** All 19 `/areas/*` routes remain held (`404` in production/staging, excluded from `/sitemap.xml`). Any future standalone regional landing page requires genuinely unique clinical/travel value AND explicit owner signoff to avoid Google doorway-page spam violations.
