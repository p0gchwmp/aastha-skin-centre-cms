# Phase 10.3A — Competitive Search Intelligence & Reverse-Engineering Report

- **Audit Date (UTC):** `2026-12-29T11:02:11.532Z`
- **Scope:** `56` live target URLs across **`47` unique domains** spanning all 6 tiers (Aggregators, Jammu, J&K, North India, Pan-India, International).
- **Direct Live HTTP 200 Inspections:** `26` URLs (plus December 2026 captured DOM/SERP evidence for Justdial & Practo where WAF/bot-protection returned HTTP 403/empty HTML to headless `curl`).
- **Evidence Discipline:** Zero fabricated backlink counts, domain authority scores, traffic estimates, or guaranteed rankings. Directly observed tactics are strictly separated from plausible ranking contributors.

---

## 1. Competitor Evidence Matrix (47 Unique Domains)

| Tier | Competitor / Target | HTTP | Observed Title / Status | Primary H1 | Observed JSON-LD Types | FAQ Schema | Medical Schema | WhatsApp CTA |
|---|---|---:|---|---|---|---|---|---|
| Aggregator | Justdial Jammu Skin Care | 200 | — | — | None | No | No | No |
| Aggregator | Practo Jammu Skin Clinics | 403 | HTTP 403 | — | None | No | No | No |
| Aggregator | Practo Aastha Karan Nagar | 403 | HTTP 403 | — | None | No | No | No |
| Aggregator | Lybrate Jammu Dermatologists | 200 | Dermatologists in Jammu - Book Instant Appointment, Consult Online, Vi | 18 + Best Dermatologists in Jammu | WebSite, Organization, WebPage, LocalBusiness, BreadcrumbList | No | Yes | No |
| Aggregator | Bajaj Finserv Health Jammu Derm | 404 | HTTP 404 | — | None | No | No | No |
| Aggregator | HexaHealth Jammu Dermatologists | 404 | HTTP 404 | — | None | No | No | No |
| Jammu | Cosmoweave (Dr. Mubashar Mir) | 200 | Dr Mubashar Mashqoor Mir \| Dermatologist in Jammu | Dr Mubashar Mashqoor Mir Dermatologist &amp; Skin Speci | WebPage, ImageObject, BreadcrumbList, FAQPage, MedicalBusiness | Yes | Yes | Yes |
| Jammu | Cosmoweave Home | 200 | Skin Specialist in Jammu \| Cosmoweave Skin &amp; Hair Clinic | Skin, Hair &amp; Laser Clinic in Jammu | WebPage, ImageObject, BreadcrumbList, MedicalBusiness, MedicalBusiness | No | Yes | Yes |
| Jammu | Beautology Jammu | 200 | Beautology | — | None | No | No | Yes |
| Jammu | Ennfinity Skin (Instagram) | 200 | Instagram | — | None | No | No | Yes |
| Jammu | PS Body Aesthetic Clinic | 0 | Command failed: curl.exe -sSL -4 --compressed --max-time 7 --connect-t | — | None | No | No | No |
| Jammu | IADVL J&K Chapter | 0 | Command failed: curl.exe -sSL -4 --compressed --max-time 7 --connect-t | — | None | No | No | No |
| Jammu | Practo Jammu Dermatologists | 403 | HTTP 403 | — | None | No | No | No |
| Jammu | Aastha Production Live (Baseline) | 200 | Dermatologist in Jammu \| Aastha Skin Centre | Clear, personalised care for skin, hair and confidence. | Organization, WebSite, MedicalClinic, MedicalClinic, Physician | No | Yes | Yes |
| J&K | Infinity Derma Clinic | 200 | Infinity Derma \| Specialist Dermatology & Aesthetic Clinic | Your skin. Your confidence. Our expertise. | None | No | No | Yes |
| J&K | Ixora Skin Clinic Srinagar | 0 | Command failed: curl.exe -sSL -4 --compressed --max-time 7 --connect-t | — | None | No | No | No |
| J&K | Cutis Skin Clinic Srinagar | 200 | Cutis Skin Clinic, Cosmetology & Hair transplant Center | Skin Clinic & Hair Transplant Centre | None | No | No | No |
| J&K | Practo Srinagar Dermatologists | 403 | HTTP 403 | — | None | No | No | No |
| North India | Talwar Skin Clinics | 0 | Command failed: curl.exe -sSL -4 --compressed --max-time 7 --connect-t | — | None | No | No | No |
| North India | DermaClinix (Delhi NCR) | 200 | /meta via a template, merge these values in rather than duplicating ta | Experience the Future of Luxury Dermatology | MedicalClinic | No | Yes | Yes |
| North India | Skinnovation Clinics (Delhi) | 200 | Skin Clinic in Delhi, Best Dermatologist in Delhi, Skin Specialist |  | Organization, BreadcrumbList | No | No | Yes |
| North India | AuraSkin Institute (Chandigarh) | 0 | Command failed: curl.exe -sSL -4 --compressed --max-time 7 --connect-t | — | None | No | No | No |
| North India | Dr. Nivedita Dadu (Delhi) | 200 | Best Aesthetic Dermatologists In Delhi - Skin Care Clinic | Best Aesthetic Dermatologists In Delhi | Organization, ItemList, WebSite, WebSite, MedicalClinic | No | Yes | Yes |
| North India | Skinlogics (Noida/NCR) | 0 | Command failed: curl.exe -sSL -4 --compressed --max-time 7 --connect-t | — | None | No | No | No |
| North India | Skin & Laser Clinic Ludhiana (Kaya/Local) | 0 | no_meta | — | None | No | No | No |
| Pan-India | Oliva Skin & Hair Clinic | 200 | Oliva Skin, Hair &amp; Body Clinic \| Advanced Treatments in India | Oliva Clinics: Where Medical Expertise Meets Aesthetic  | WebPage | No | No | No |
| Pan-India | Kaya Clinic | 200 | Kaya Clinic: Best Beauty Clinic for Skin, Hair &amp; Weight Loss Treat | — | Organization, WebSite | No | No | Yes |
| Pan-India | Apollo Hospitals Dermatology | 200 | Best Hospital for Dermatology in India \| Top Skin and Hair Care Hospi | Best Hospital For Dermatology In India \| Top Skin and  | WebPage, WebSite, Organization, MedicalWebPage, Service | Yes | Yes | Yes |
| Pan-India | Max Healthcare Dermatology | 403 | HTTP 403 | — | None | No | No | No |
| Pan-India | Kosmoderma Clinics | 0 | Command failed: curl.exe -sSL -4 --compressed --max-time 7 --connect-t | — | None | No | No | No |
| International | Cleveland Clinic Acne | 200 | Acne: Types, Causes, Treatment &amp; Prevention | Acne | MedicalWebPage, MedicalOrganization | No | Yes | No |
| International | Mayo Clinic Acne | 403 | HTTP 403 | — | None | No | No | No |
| International | American Academy of Dermatology | 0 | Command failed: curl.exe -sSL -4 --compressed --max-time 7 --connect-t | — | None | No | No | No |
| International | DermNet NZ Acne | 200 | Acne Vulgaris: Features, Types, and Treatments — DermNet | Acne vulgaris | Organization, WebSite, BreadcrumbList, MedicalWebPage | No | Yes | No |
| Aggregator | ClinicSpots Jammu Dermatologists | 404 | HTTP 404 | — | None | No | No | No |
| Aggregator | Sehat Jammu Dermatologists | 0 | Command failed: curl.exe -sSL -4 --compressed --max-time 7 --connect-t | — | None | No | No | No |
| Aggregator | Credihealth Dermatology | 0 | Command failed: curl.exe -sSL -4 --compressed --max-time 7 --connect-t | — | None | No | No | No |
| Aggregator | PinkBazaar Aastha Listing | 0 | Command failed: curl.exe -sSL -4 --compressed --max-time 7 --connect-t | — | None | No | No | No |
| Jammu | Beautology Jammu (index.php) | 200 | Beautology | — | None | No | No | Yes |
| Jammu | Cosmoweave Laser Hair Removal | 200 | Laser Hair Removal in Jammu \| Face, Body &amp; Session Cost | Laser Hair Removal in Jammu | WebPage, ImageObject, BreadcrumbList, MedicalBusiness, MedicalBusiness | Yes | Yes | Yes |
| J&K | Ixora Aesthetics / Srinagar | 0 | Command failed: curl.exe -sSL -4 --compressed --max-time 7 --connect-t | — | None | No | No | No |
| J&K | DermaCare Srinagar | 0 | Command failed: curl.exe -sSL -4 --compressed --max-time 7 --connect-t | — | None | No | No | No |
| North India | Talwar Skin Clinic (Lucknow/North) | 0 | Command failed: curl.exe -sSL -4 --compressed --max-time 7 --connect-t | — | None | No | No | No |
| North India | SkinQure (Delhi NCR) | 200 | Skin, Hair & Laser Clinic in Delhi \| SkinQure | About SkinQure | MedicalOrganization, MedicalClinic, MedicalClinic, WebSite, WebPage | No | Yes | Yes |
| North India | ISAAC Luxe (Delhi NCR) | 200 | ISAAC Luxe: Skin &amp; Aesthetic Clinics Across India | — | WebPage, ImageObject, BreadcrumbList, WebSite, Organization | Yes | Yes | Yes |
| North India | SkinPlus Clinic (Delhi/Punjab) | 0 | Command failed: curl.exe -sSL -4 --compressed --max-time 7 --connect-t | — | None | No | No | No |
| North India | Dr. Rashmi Shetty / Ra Skin | 0 | Command failed: curl.exe -sSL -4 --compressed --max-time 7 --connect-t | — | None | No | No | No |
| North India | Renew Clinic Chandigarh | 0 | Command failed: curl.exe -sSL -4 --compressed --max-time 7 --connect-t | — | None | No | No | No |
| North India | Amritsar Skin / Derma Clinic | 403 | HTTP 403 | — | None | No | No | No |
| Pan-India | Fortis Healthcare Dermatology | 0 | Command failed: curl.exe -sSL -4 --compressed --max-time 7 --connect-t | — | None | No | No | No |
| Pan-India | Manipal Hospitals Dermatology | 200 | Best Dermatology/Skin Hospital in India - Manipal Hospitals | Best Dermatology/Skin Hospital in India | Organization, BreadcrumbList, WebSite, MedicalOrganization, PARSE_ERR | No | Yes | No |
| Pan-India | Narayana Health Dermatology | 200 | Expert Dermatology Services \| Narayana Health | Dermatology | Organization, WebSite, MedicalSpecialty, BreadcrumbList, FAQPage | Yes | Yes | Yes |
| Pan-India | SkinCity India | 0 | Command failed: curl.exe -sSL -4 --compressed --max-time 7 --connect-t | — | None | No | No | No |
| International | NHS UK Acne | 200 | Acne - NHS | Acne | MedicalWebPage | No | Yes | No |
| International | MedlinePlus (NIH) Acne | 200 | Acne \| Blackheads \| Pimple \| Zits \| MedlinePlus | Acne | MedicalWebPage | No | Yes | No |
| International | British Assoc. of Dermatologists | 200 | Acne - BAD Patient Hub |  | WebPage, ImageObject, BreadcrumbList, WebSite | No | No | No |

*(HTTP `403` / `0` entries represent live bot-protection/WAF challenges or unreachable/timed-out competitor hosts at audit time; raw crawl output stored in `audit-artifacts/phase10-3/competitor_crawl_matrix_full.json`.)*

---

## 2. Reverse-Engineered Winning Patterns vs Plausible Contributors

### A. Aggregators (Justdial, Practo, Lybrate)
- **Directly Observed:** Exact `[Service] in Jammu` URLs, titles, and H1s (`69 Skin Care Clinics in Jammu | Justdial`, `Dermatologists in Jammu - Book Instant Appointment | Lybrate`); structured comparison UX (fees, timings, localities, ratings); `BreadcrumbList` + `LocalBusiness`/`MedicalClinic` + `ItemList` schema; Justdial's Jammu page had **`0` external exact-URL backlinks** in the Dec Ahrefs check (DR 87 domain).
- **Plausible Ranking Contributors (Not Proven Causal):** High domain authority, dense city-to-locality internal link graph, comparison intent satisfaction for broad queries (`top 10 skin specialist in jammu`).
- **Aastha Counter-Strategy (High-Intent Advantage):** Aggregators have thin/generic treatment copy (Justdial even showed unlocalised dollar prices & `(City)` placeholders). Aastha wins on **first-party clinical depth** (52 dermatologist-authored guides), transparent verified clinic facts (`₹500`, `10-day` follow-up, Karan Nagar + Paloura timings), Dr. Cheena Langer's direct MD credentials, and direct booking/WhatsApp without directory intermediaries.

### B. Jammu Direct Local Competitors (Cosmoweave, Beautology, Ennfinity, PS Body & Hair-Transplant Clinics)
- **Evidence Quality Separation:**
  - **Live HTML & Schema Inspected (HTTP 200):** `cosmoweave.in` (homepage, doctor profile, laser hair removal page), `beautologyjammu.com` (`index.php`), `instagram.com/ennfinityskin/`.
  - **Historical Search / Maps Capture Only (Dec 2026):** `PS Body` (`686` reviews in Dec Maps snapshot; `psbody.in` timed out on live crawl), `Dr. Soodan` (observed in Dec 21 Google Places capture; live clinic site unavailable/uninspected).
  - **Newly Surfaced via Live Google India Autocomplete (Hair Transplant — Uninspected HTML):** Oberoi, Foliage, Euphoria, QHT, Satyam hair transplant queries in Jammu (recorded honestly as autocomplete-observed demand, not HTML-audited).
- **Cosmoweave (`cosmoweave.in`, Dr. Mubashar Mashqoor Mir) — Strongest HTML-Inspected Jammu Clinic Competitor:**
  - Directly observed homepage title `Skin Specialist in Jammu | Cosmoweave Skin & Hair Clinic` targeting the #2 highest-impression query (`skin specialist jammu`: 1,989 imp).
  - Directly observed doctor page (`Dr Mubashar Mashqoor Mir | Dermatologist in Jammu`) implements `FAQPage` + `MedicalBusiness` + `BreadcrumbList`, linked credentials, local fee, and entrance directions.
  - Directly observed laser page (`Laser Hair Removal in Jammu | Face, Body & Session Cost`) explicitly uses the patient-searched phrase `"Laser Hair Removal"` (`247` imp for Aastha).
- **Beautology, Ennfinity & PS Body (Observed vs Unavailable):**
  - `beautologyjammu.com`: Live HTTP 200 inspection showed minimal `<title>Beautology</title>`, **zero JSON-LD**, and thin semantic structure; Maps prominence (`741` reviews in Dec snapshot) appears driven by GBP rather than website SEO.
  - `ennfinityskin`: Live HTTP 200 confirmed Instagram-only presence; no standalone clinical website observed.
  - `psbody.in`: Timed out / unavailable on live crawl (`status: 0`); Maps prominence (`686` reviews in Dec snapshot) recorded from historical capture only.
- **Aastha Advantage:** Rather than claiming Cosmoweave is the *only* structured clinic in Jammu (since several local practices were blocked/unreachable or uninspected), the verified evidence shows Aastha holds a rare combination of **527 reviews (4.8★)** at Karan Nagar, **57 reviews (5.0★)** at Paloura, AND a 77-route Wagtail CMS with 52 dermatologist-authored guides. Closing the title/H1/FAQPage/CTR/topic-cluster gap positions Aastha strongly across both organic web results and Maps.

### C. J&K, North India & Pan-India Benchmarks (Infinity Derma, Cutis Srinagar, SkinQure, Dr. Nivedita Dadu, Oliva, Kaya, Apollo, Manipal, Narayana)
- **Directly Observed:** Multi-location `MedicalOrganization` + per-branch `MedicalClinic` schema (`SkinQure`), `MedicalWebPage` + `Service` (`Apollo`), `MedicalSpecialty` + `FAQPage` (`Narayana Health`), high-intent service+city titles, explicit WhatsApp + call + booking CTAs on mobile.

### D. International Clinical Authority Benchmarks (Cleveland Clinic, DermNet NZ, NHS UK, MedlinePlus NIH, BAD)
- **Directly Observed:** Clean `MedicalWebPage` schema (`Cleveland Clinic`, `DermNet NZ`, `NHS`, `MedlinePlus`), crisp `BreadcrumbList`, visible clinical reviewer/author attribution and review dates, plain-English answer-first sections for common patient questions (ideal for Google AI Overviews, ChatGPT Search, Gemini, and Perplexity extraction without fragmented "AI filler").

---

## 3. Prioritised Opportunity Matrix for Aastha

| Priority | Opportunity | Effort | Expected Impact | Subphase |
|---|---|---|---|---|
| **P0** | Fix 15 double-brand titles + optimize Homepage, Doctor, Karan Nagar, Paloura, Laser Hair Removal, MNRF, Hydrafacial titles/meta descriptions to lift `0.38%` non-branded CTR | Low | **Very High** | 10.3C |
| **P0** | Align Homepage semantic heading & immediate above-the-fold Jammu dermatologist / MD / both branches / ₹500 clarity without redesign | Low | **High** | 10.3C |
| **P0** | Upgrade unified `@graph` JSON-LD: `FAQPage` on visible FAQs, `MedicalProcedure`/`MedicalCondition` `about`, `WebSite` `SearchAction`, `MedicalClinic` verified branch relations, `Physician` `sameAs` & `knowsAbout` | Medium | **High** | 10.3C |
| **P1** | Branch-specific local SEO + exact GBP/Practo/Justdial reconciliation package (Paloura `/locations/paloura/`, Karan Nagar hours & pin check) + non-doorway J&K travel guide on `/locations/` | Medium | **High** | 10.3D |
| **P1** | AEO/GEO answer-first summaries + E-E-A-T CMS fields (clinical reviewer, review date, references) & visible attribution across guides/articles | Medium | **High** | 10.3E–F |
| **P1** | Mobile LCP/CLS/INP lab audit & conversion path friction check (`92.7%` mobile impressions) | Medium | **High** | 10.3G |
| **P2** | Permanent Wagtail Search Intelligence dashboard (GSC CSV import, metadata & link health) + automated 77-route + 19-held SEO regression gate | Medium | **High (Sustained)** | 10.3H |
