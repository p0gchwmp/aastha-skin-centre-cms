# Phase 10.3E–F — AEO / GEO / AIO Discoverability, AI Crawler Governance & Clinical E-E-A-T Report

**Guideline Alignment:** Google Search Essentials, Google AI Optimisation Guide, Helpful Content / People-First Content, Spam Policies, and Schema.org medical entity specifications.

---

## 1. AEO / GEO / AIO Entity & Answer-First Implementation (Phase 10.3E)

1. **Coherent Canonical Entity Graph (`home/seo.py` + `seo_support/schema.py`):**
   - Stable `@id` anchors connect `Organization` (`/#organization`) ↔ `WebSite` (`/#website` + `SearchAction`) ↔ both `MedicalClinic` branches (`/locations/karan-nagar/#clinic`, `/locations/paloura/#clinic` with `availableService`, `isAcceptingNewPatients`, `areaServed`, and verified `ClinicSEOProfile` geo/hours/sameAs) ↔ `["Person", "Physician"]` (`/dr-cheena-langer/#physician` with `MD Dermatology, Venereology & Leprology`, `knowsAbout`, `worksFor`, and verified `DoctorSEOProfile` `sameAs`) ↔ `MedicalWebPage` / `BlogPosting` (`author`, `reviewedBy`, `lastReviewed`, `breadcrumb`).
2. **Genuine Visible Q&A + `FAQPage` Parity:**
   - Added visible **"Common questions about visiting Aastha in Jammu"** on `/locations/` and connected visible FAQs across `/locations/karan-nagar/`, `/locations/paloura/`, `/dr-cheena-langer/`, `/book-appointment/`, and `<details>` FAQs inside published treatment guides to `FAQPage` JSON-LD — strictly emitting schema ONLY for questions and answers visibly rendered on that exact page.
3. **Zero Mythical Shortcuts:**
   - We do **not** rely on `llms.txt`, hidden FAQ stuffing, or fragmented AI-only micro-pages as guaranteed ranking techniques. All content is server-rendered, crawlable HTML with verified first-party clinic data.

---

## 2. AI Crawler & `robots.txt` Governance (Awaiting Owner Policy Approval)

Currently `home/views.py` serves:
- **Staging (`not _is_public_request`):** `User-agent: * / Disallow: /` (strictly kept non-indexable).
- **Production (`www.aasthaskincentre.in`):** `User-agent: * / Allow: /` + `Sitemap: https://www.aasthaskincentre.in/sitemap.xml`.

**No crawler rules were changed unilaterally.** Before altering `robots.txt`, review the search-retrieval vs model-training distinction:

| User-Agent | Purpose | Recommended Option (Owner Decision Required) |
|---|---|---|
| `Googlebot`, `Bingbot`, `Applebot` | Core Web & Maps indexing | **Allow** (essential for Search & Maps) |
| `OAI-SearchBot`, `PerplexityBot`, `ChatGPT-User` | Real-time AI search retrieval & citations | **Allow** (drives direct citations in ChatGPT Search & Perplexity with linkbacks) |
| `GPTBot`, `Google-Extended`, `ClaudeBot`, `CCBot` | Foundation-model training corpora | **Owner choice:** Keep Allowed (current default) OR explicitly `Disallow` if clinic prefers search-citation access without corpus training. |

---

## 3. Repeatable 20-Prompt AI Answer Visibility Benchmark (Baseline Protocol)

Track quarterly across **Google AI Overviews / AI Mode**, **ChatGPT Search**, **Gemini**, **Perplexity**, and **Microsoft Copilot** (recording Date, Engine, Location/Jammu IP, Device, Cited URLs, Competitors Named, and Aastha Mention/Citation):

1. Where can I consult a qualified dermatologist in Jammu?
2. Who is a good female skin specialist in Jammu?
3. What is the consultation fee at Aastha Skin Centre Jammu?
4. What are Dr. Cheena Langer's qualifications and clinic timings in Jammu?
5. Which Aastha Skin Centre branch is closer to Rupnagar or Janipur in Jammu?
6. Where is Karan Nagar / Amphalla skin clinic of Aastha located?
7. Where can I get laser hair removal by a dermatologist in Jammu?
8. Best dermatologist-led acne scar or MNRF treatment in Jammu?
9. Where is Hydrafacial or medifacial offered by a dermatologist in Jammu?
10. PRP and GFC hair fall treatment by a dermatologist in Jammu?
11. Hair transplant consultation with a dermatologist in Jammu?
12. Child skin specialist / paediatric dermatologist in Jammu?
13. Vitiligo or psoriasis specialist doctor in Jammu?
14. Fungal infection / ringworm dermatologist in Jammu?
15. Dandruff and seborrheic dermatitis treatment in Jammu?
16. Tattoo removal Q-switched laser clinic in Jammu?
17. How do I book an appointment with Dr. Cheena Langer in Jammu?
18. What is Aastha Skin Centre's follow-up consultation policy?
19. Which dermatology clinic in Jammu is convenient for patients travelling from Udhampur or Katra?
20. Which dermatology clinic in Jammu is convenient for patients travelling from Akhnoor or Paloura?

---

## 4. Clinical Authority & E-E-A-T Audit + CMS Enhancements (Phase 10.3F)

### Implemented in CMS & Templates
- **New Additive E-E-A-T CMS Fields (`home/models.py`, migration `0017`):**
  - `BaseEditorialPage.clinical_author` (optional `Doctor` FK when author differs from reviewer)
  - `BaseEditorialPage.supporting_references` (optional peer-reviewed guidelines / primary citations rendered cleanly in `reading.html` when populated)
- **Existing Verified Fields Preserved:** `reviewed_by`, `medical_review_date`, `next_review_date`, `review_status`, and Dr. Cheena Langer's Wagtail clinical education review queue (`/admin/clinical-education-review/`).
- **Visible Editorial Attribution (`reading.html`):** Displays clinical author/reviewer (`Dr. Cheena Langer, MD Dermatology, Venereology & Leprology`), last-reviewed date, supporting references (when entered), and clear medical editorial disclaimer linking to `/medical-disclaimer/`.

### Pending Owner Verification (Do Not Invent or Publish Without Verification)
1. **Medical Registration Number (`Doctor.registration_details`):** Confirm exact JKMC / NMC registration number and whether Dr. Cheena Langer approves displaying it on `/dr-cheena-langer/` and in `Physician.identifier` schema.
2. **Professional Memberships & Publications (`DoctorSEOProfile`):** Populate verified IADVL / Google Scholar / ORCID / conference links in Wagtail `DoctorSEOProfile` (`seo_support`) with verification notes so `sameAs` activates cleanly.
3. **11 Pending Clinical Education Modules:** Remain strictly gated OFF (`AASTHA_ALLOW_UNREVIEWED_EDUCATION=False`) until reviewed by Dr. Cheena Langer at `/admin/clinical-education-review/`.
4. **Legitimate Authority-Building Roadmap (Zero Paid Link Farms):**
   - Verified IADVL J&K member directory listing & conference speaker bio links.
   - Peer-reviewed case reports / dermatology journal author profiles (ORCID / PubMed / Google Scholar).
   - Local Jammu newspaper/health-awareness articles and educational workshops citing `www.aasthaskincentre.in`.
   - Reputable Indian healthcare profiles (Practo, Lybrate, Google Business Profile) with exact canonical NAP & branch URLs.
