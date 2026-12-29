# Phase 10.3B — Search Console Intelligence & Complete 77-Route Keyword-to-URL Architecture

- **Real GSC Window:** `2026-09-20` to `2026-12-19` (91 days, Web search, India = `96.8%` of impressions)
- **Sitewide Totals:** **`52,344` impressions**, **`707` clicks** (`1.35%` CTR), impression-weighted avg position **`6.23`**
- **Device Split:** **Mobile = `48,540` imp (`92.7%`) / `638` clicks (`1.31%` CTR, pos `6.01`)**; Desktop = `3,467` imp (`6.6%`) / `59` clicks (`1.70%` CTR, pos `9.32`); Tablet = `337` imp / `10` clicks (`2.97%` CTR)
- **Search Appearance:** Translated results = `1,039` imp / `9` clicks (`0.87%` CTR, pos `7.75`) — confirms active Hindi/regional search demand
- **Branded vs Non-Branded (Top 1,000 Queries):**
  - **Branded:** `3,113` imp, `159` clicks (**`5.11%` CTR**)
  - **Non-Branded:** `22,472` imp, `85` clicks (**`0.38%` CTR**) — **primary growth lever!**

---

## 1. Missing Exact Query-to-Landing-Page Export Status (Zero Fabrication)

The supplied `Aastha-Search-Console.xlsx` contains separate unfiltered `Queries` (1,000 rows) and `Pages` (131 rows) tabs, which cannot be mathematically joined. No live Search Console API credentials exist in this local environment.

**Exact Owner Action Requested (Optional, 2 minutes in Search Console):**
1. Open Google Search Console → **Performance → Search results** (`Web`, `Last 3 months`).
2. Add filter **Query → Exact query = `dermatologist jammu`**, click the **Pages** tab, and export CSV (or screenshot the URL rows below the chart).
3. Repeat with **Query → Exact query = `skin specialist jammu`**.
*(Until supplied, Aastha preserves its clean architectural role split: `/` = broad Jammu clinic/dermatologist queries, `/dr-cheena-langer/` = doctor-name & female-dermatologist credentials, `/locations/karan-nagar/` & `/locations/paloura/` = neighbourhood/branch intent, `/treatments/<slug>/` = procedure/condition intent.)*

---

## 2. Priority Non-Branded CTR & Ranking Opportunities (Real GSC Data)

| Query Cluster | Impressions | Clicks | Current CTR | Avg Pos | Target URL | Root Diagnosis |
|---|---:|---:|---:|---:|---|---|
| `dermatologist jammu` + `dermatologist in jammu` | 3,646 | 5 | 0.14% | 5.69 | `/` | Page-1 rank, but snippet lacks `Skin Clinic`, `MD Dermatology`, Karan Nagar & Paloura, and ₹500 clarity |
| `skin specialist jammu` + `skin specialist in jammu` | 2,850 | 10 | 0.35% | 7.10 | `/` | Title omits `"Skin Specialist"`; Cosmoweave puts `"Skin Specialist in Jammu"` first |
| `best dermatologist jammu` / `in jammu` | 2,203 | 10 | 0.45% | 5.18 | `/` | Strong position (~5); needs trust-forward snippet (MD Dermatology, 2 Jammu branches) without banned superlatives |
| `skin doctor jammu` / `near me` | 1,418 | 7 | 0.49% | 5.42 | `/` + `/locations/` | Clear "Skin Specialist & Dermatologist" phrasing + branch locality links |
| `mnrf treatment` | 454 | 0 | 0.00% | 3.83 | `/treatments/mnrf-treatment/` | Position 3.83 with 0 clicks — needs compelling clinical meta title/description |
| `hydra facial price in jammu` + `hydra facial jammu` | 538 | 2 | 0.37% | 7.45 | `/treatments/hydrafacial-medifacial/` | Overlong title (68 chars); address consultation-led pricing transparency honestly without inventing package rates |
| `laser hair removal jammu` | 247 | 2 | 0.81% | 6.32 | `/treatments/laser-hair-reduction/` | Title says `"Laser Hair Reduction"` only; include `"Laser Hair Removal & Reduction"` while keeping `/treatments/laser-hair-reduction/` URL intact! |
| `lady skin specialist in jammu` / female derm | 236 | 2 | 0.85% | 5.40 | `/dr-cheena-langer/` & `/` | Naturally highlight Dr. Cheena Langer as female MD dermatologist in Jammu |
| `tattoo removal jammu` | 152 | 1 | 0.66% | 5.49 | `/treatments/laser-tattoo-removal/` | Already earning Google jump-to-section sitelinks (`#what-is-laser-tattoo-removal`) — preserve anchors! |
| `hair transplant jammu` | 129 | 2 | 1.55% | 9.05 | `/treatments/hair-transplant/` | Strengthen internal linking from `/` & `/dr-cheena-langer/` + FAQ schema |
| Regional J&K (`udhampur`, `akhnoor`, `kathua`, `kashmir`) | 102+ | 2 | 1.96% | 5–12 | `/locations/` (regional travel section) | Real regional demand exists — serve via honest Jammu visit-planning guide, NOT doorway `/areas/*` pages |

---

## 3. Cannibalisation, Legacy Anchor & Intent-Gap Findings

1. **Zero Duplicate URL Cannibalisation in Live Sitemap:** All 76 sitemap URLs + `/search/` have distinct slugs. However, `/treatments/pigmentation-treatment/` vs `/treatments/melasma-treatment/` and `/treatments/acne-treatment/` vs `/treatments/acne-scar-treatment/` vs `/treatments/mnrf-treatment/` must maintain clear parent-child internal links so broad vs procedure queries reinforce rather than compete.
2. **Preserve High-Impression Fragment Anchors (`#...`):** GSC Pages confirms Google indexes and displays jump-to-section links for `/book-appointment/#appointment-form` (`177` imp, `21` clicks, `11.86%` CTR!) and section anchors on `laser-tattoo-removal`, `laser-hair-reduction`, `prp-gfc-hair-treatment`, `hydrafacial-medifacial`, `paediatric-dermatology`, `rf-skin-tightening`, and `vitiligo-treatment`. **Never break or rename heading `id`s on these pages.**
3. **15 Double-Brand Titles (`| Aastha Skin | Aastha Skin Centre`)**: Directly waste 16–22 pixels in mobile SERP titles and reduce click confidence across `/about/`, `/contact/`, `/book-appointment/`, `/locations/`, `/blog/`, and all 10 Skin Journal articles.
4. **Karan Nagar vs Paloura Branch CTR Gap:** Paloura (`4.53%` CTR on `928` imp) outperforms Karan Nagar (`1.68%` CTR on `953` imp) by 2.7× in organic search — Karan Nagar's title (`74` chars, truncated on mobile) and branch-specific landmark copy (`Amphalla Chowk, Lane 2`) need tightening.

---

## 4. Complete 77-Route Keyword-to-URL Map

| URL Path | Search Intent | Primary Target Keywords | Secondary / Regional / Patient-Language Variants | GSC 90-Day Baseline |
|---|---|---|---|---|
| `/` | Transactional / Local | dermatologist jammu, skin specialist jammu, skin clinic in jammu | best dermatologist in jammu, skin doctor jammu, lady skin specialist in jammu | 36347 imp / 313 clk (pos 5.4) |
| `/about/` | Brand / Trust | about aastha skin centre jammu | aastha skin and dermato-cosmetic centre jammu | 483 imp / 6 clk (pos 9.42) |
| `/blog/` | Informational / Editorial | dermatology blog jammu, skin care articles dermatologist | acne guide dermatologist india, post acne marks advice | 1 imp / 0 clk (pos 4.0) |
| `/blog/acne-like-eruptions/` | Informational (Journal) | acne like eruptions treatment advice | acne like eruptions dermatologist jammu, what causes acne like eruptions | 33 imp / 0 clk (pos 10.64) |
| `/blog/acne-nodules/` | Informational (Journal) | acne nodules treatment advice | acne nodules dermatologist jammu, what causes acne nodules | 10 imp / 0 clk (pos 7.4) |
| `/blog/acne-papules/` | Informational (Journal) | acne papules treatment advice | acne papules dermatologist jammu, what causes acne papules | 6 imp / 0 clk (pos 7.33) |
| `/blog/acne-pustules/` | Informational (Journal) | acne pustules treatment advice | acne pustules dermatologist jammu, what causes acne pustules | 669 imp / 0 clk (pos 15.37) |
| `/blog/blackheads/` | Informational (Journal) | blackheads treatment advice | blackheads dermatologist jammu, what causes blackheads | 9 imp / 0 clk (pos 13.67) |
| `/blog/cystic-acne/` | Informational (Journal) | cystic acne treatment advice | cystic acne dermatologist jammu, what causes cystic acne | 0 / below export cutoff |
| `/blog/oily-skin-and-acne/` | Informational (Journal) | oily skin and acne treatment advice | oily skin and acne dermatologist jammu, what causes oily skin and acne | 0 / below export cutoff |
| `/blog/post-acne-dark-marks/` | Informational (Journal) | post acne dark marks treatment advice | post acne dark marks dermatologist jammu, what causes post acne dark marks | 3 imp / 0 clk (pos 11.67) |
| `/blog/post-acne-red-marks/` | Informational (Journal) | post acne red marks treatment advice | post acne red marks dermatologist jammu, what causes post acne red marks | 32 imp / 0 clk (pos 9.12) |
| `/blog/whiteheads/` | Informational (Journal) | whiteheads treatment advice | whiteheads dermatologist jammu, what causes whiteheads | 2 imp / 0 clk (pos 10.0) |
| `/book-appointment/` | Transactional | book dermatologist appointment jammu, aastha clinic appointment | skin specialist appointment jammu whatsapp, consultation fee aastha | 177 imp / 21 clk (pos 12.24) |
| `/conditions/` | Informational / Concern Hub | skin and hair concerns jammu, skin problems dermatologist jammu | acne hair fall pigmentation fungal rash specialist jammu | 11 imp / 0 clk (pos 8.09) |
| `/contact/` | Local Contact | aastha skin centre contact number jammu | dr cheena langer phone number whatsapp jammu | 704 imp / 2 clk (pos 8.64) |
| `/dr-cheena-langer/` | Navigational / E-E-A-T | dr cheena langer, dr cheena langer jammu | female dermatologist in jammu, lady skin specialist jammu, md dermatologist jammu | 2548 imp / 115 clk (pos 5.07) |
| `/locations/` | Local Hub / Regional | aastha skin centre jammu locations, skin clinic near me jammu | dermatologist near jammu, skin clinic for udhampur kathua samba akhnoor patients | 642 imp / 1 clk (pos 8.23) |
| `/locations/karan-nagar/` | Local Branch | dermatologist in karan nagar jammu, skin clinic amphalla chowk | skin specialist near amphalla jammu, aastha clinic karan nagar timings | 953 imp / 16 clk (pos 6.95) |
| `/locations/paloura/` | Local Branch | dermatologist in paloura jammu, skin clinic paloura chowk | skin specialist near rupnagar janipur muthi bantalab jammu | 928 imp / 42 clk (pos 6.75) |
| `/medical-disclaimer/` | Utility / Trust | aastha skin centre medical disclaimer | clinic policy / site search | 150 imp / 0 clk (pos 10.09) |
| `/privacy-policy/` | Utility / Trust | aastha skin centre privacy policy | clinic policy / site search | 22 imp / 0 clk (pos 12.5) |
| `/search/` | Utility / Trust | aastha skin centre search | clinic policy / site search | 0 / below export cutoff |
| `/terms-and-conditions/` | Utility / Trust | aastha skin centre terms and conditions | clinic policy / site search | 62 imp / 0 clk (pos 8.5) |
| `/treatments/` | Commercial Directory | dermatology treatments in jammu, skin and hair treatments jammu | laser skin clinic jammu, cosmetic dermatology jammu | 124 imp / 0 clk (pos 15.85) |
| `/treatments/acne-scar-treatment/` | Commercial / Clinical Guide | acne scar treatment in jammu | acne scar treatment in jammu, pimple marks laser jammu | 161 imp / 1 clk (pos 7.13) |
| `/treatments/acne-treatment/` | Commercial / Clinical Guide | acne treatment in jammu | acne treatment in jammu, pimple doctor jammu | 143 imp / 2 clk (pos 6.59) |
| `/treatments/alopecia-areata-treatment/` | Commercial / Clinical Guide | alopecia areata treatment in jammu | alopecia areata treatment jammu, alopecia areata treatment dermatologist jammu | 136 imp / 6 clk (pos 7.13) |
| `/treatments/black-neck-acanthosis-nigricans-treatment/` | Commercial / Clinical Guide | black neck acanthosis nigricans treatment in jammu | black neck acanthosis nigricans treatment jammu, black neck acanthosis nigricans treatment dermatologist jammu | 63 imp / 0 clk (pos 8.16) |
| `/treatments/botulinum-toxin-dermal-fillers/` | Commercial / Clinical Guide | botulinum toxin dermal fillers in jammu | botulinum toxin dermal fillers jammu, botulinum toxin dermal fillers dermatologist jammu | 238 imp / 3 clk (pos 6.18) |
| `/treatments/chemical-peels/` | Commercial / Clinical Guide | chemical peels in jammu | chemical peels jammu, chemical peels dermatologist jammu | 172 imp / 3 clk (pos 6.3) |
| `/treatments/chickenpox-scar-treatment/` | Commercial / Clinical Guide | chickenpox scar treatment in jammu | chickenpox scar treatment jammu, chickenpox scar treatment dermatologist jammu | 267 imp / 2 clk (pos 9.33) |
| `/treatments/contact-dermatitis-treatment/` | Commercial / Clinical Guide | contact dermatitis treatment in jammu | contact dermatitis treatment jammu, contact dermatitis treatment dermatologist jammu | 63 imp / 0 clk (pos 8.81) |
| `/treatments/corn-removal-treatment/` | Commercial / Clinical Guide | corn removal treatment in jammu | corn removal treatment jammu, corn removal treatment dermatologist jammu | 198 imp / 3 clk (pos 8.81) |
| `/treatments/cryolipolysis-body-contouring/` | Commercial / Clinical Guide | cryolipolysis body contouring in jammu | cryolipolysis body contouring jammu, cryolipolysis body contouring dermatologist jammu | 126 imp / 3 clk (pos 6.23) |
| `/treatments/cyst-lipoma-removal/` | Commercial / Clinical Guide | cyst lipoma removal in jammu | cyst lipoma removal jammu, cyst lipoma removal dermatologist jammu | 199 imp / 6 clk (pos 5.73) |
| `/treatments/dark-circles-under-eye-treatment/` | Commercial / Clinical Guide | dark circles under eye treatment in jammu | dark circles under eye treatment jammu, dark circles under eye treatment dermatologist jammu | 241 imp / 12 clk (pos 5.97) |
| `/treatments/dark-lips-treatment/` | Commercial / Clinical Guide | dark lips treatment in jammu | dark lips treatment jammu, dark lips treatment dermatologist jammu | 637 imp / 4 clk (pos 7.07) |
| `/treatments/dpn-seborrheic-keratosis-removal/` | Commercial / Clinical Guide | dpn seborrheic keratosis removal in jammu | dpn seborrheic keratosis removal jammu, dpn seborrheic keratosis removal dermatologist jammu | 94 imp / 0 clk (pos 9.98) |
| `/treatments/eczema-atopic-dermatitis-treatment/` | Commercial / Clinical Guide | eczema atopic dermatitis treatment in jammu | eczema atopic dermatitis treatment jammu, eczema atopic dermatitis treatment dermatologist jammu | 17 imp / 0 clk (pos 10.0) |
| `/treatments/fractional-co2-laser/` | Commercial / Clinical Guide | fractional co2 laser in jammu | fractional co2 laser jammu, fractional co2 laser dermatologist jammu | 288 imp / 10 clk (pos 6.35) |
| `/treatments/freckles-treatment/` | Commercial / Clinical Guide | freckles treatment in jammu | freckles treatment jammu, freckles treatment dermatologist jammu | 200 imp / 4 clk (pos 9.05) |
| `/treatments/fungal-infection-treatment/` | Commercial / Clinical Guide | fungal infection treatment in jammu | fungal infection treatment jammu, ringworm dad khaj doctor jammu | 312 imp / 3 clk (pos 6.49) |
| `/treatments/hair-fall-treatment/` | Commercial / Clinical Guide | hair fall treatment in jammu | hair fall treatment in jammu, hair loss specialist doctor jammu | 599 imp / 7 clk (pos 8.83) |
| `/treatments/hair-transplant/` | Commercial / Clinical Guide | hair transplant in jammu | hair transplant jammu, fue hair transplant dermatologist jammu | 432 imp / 1 clk (pos 9.78) |
| `/treatments/hifu-rf-skin-tightening/` | Commercial / Clinical Guide | hifu rf skin tightening in jammu | hifu rf skin tightening jammu, hifu rf skin tightening dermatologist jammu | 113 imp / 2 clk (pos 7.73) |
| `/treatments/hifu-treatment/` | Commercial / Clinical Guide | hifu treatment in jammu | hifu treatment jammu, hifu treatment dermatologist jammu | 116 imp / 1 clk (pos 5.13) |
| `/treatments/hydrafacial-medifacial/` | Commercial / Clinical Guide | hydrafacial medifacial in jammu | hydra facial jammu, hydra facial price in jammu, medifacial dermatologist jammu | 1501 imp / 10 clk (pos 7.55) |
| `/treatments/ingrown-toenail-nail-surgery/` | Commercial / Clinical Guide | ingrown toenail nail surgery in jammu | ingrown toenail nail surgery jammu, ingrown toenail nail surgery dermatologist jammu | 107 imp / 3 clk (pos 8.05) |
| `/treatments/ipl-photofacial/` | Commercial / Clinical Guide | ipl photofacial in jammu | ipl photofacial jammu, ipl photofacial dermatologist jammu | 76 imp / 4 clk (pos 7.38) |
| `/treatments/keloid-hypertrophic-scar-treatment/` | Commercial / Clinical Guide | keloid hypertrophic scar treatment in jammu | keloid hypertrophic scar treatment jammu, keloid hypertrophic scar treatment dermatologist jammu | 142 imp / 3 clk (pos 7.42) |
| `/treatments/laser-hair-reduction/` | Commercial / Clinical Guide | laser hair reduction in jammu | laser hair removal jammu, laser hair reduction cost jammu, diode laser jammu | 799 imp / 7 clk (pos 6.53) |
| `/treatments/laser-tattoo-removal/` | Commercial / Clinical Guide | laser tattoo removal in jammu | tattoo removal jammu, q switched laser tattoo removal jammu | 662 imp / 8 clk (pos 6.21) |
| `/treatments/lichen-planus-treatment/` | Commercial / Clinical Guide | lichen planus treatment in jammu | lichen planus treatment jammu, lichen planus treatment dermatologist jammu | 147 imp / 0 clk (pos 31.07) |
| `/treatments/melasma-treatment/` | Commercial / Clinical Guide | melasma treatment in jammu | melasma treatment in jammu, jhaiya treatment dermatologist jammu | 122 imp / 1 clk (pos 6.62) |
| `/treatments/mnrf-treatment/` | Commercial / Clinical Guide | mnrf treatment in jammu | mnrf treatment jammu, microneedling rf acne scars jammu | 1020 imp / 4 clk (pos 5.31) |
| `/treatments/molluscum-contagiosum-treatment/` | Commercial / Clinical Guide | molluscum contagiosum treatment in jammu | molluscum contagiosum treatment jammu, molluscum contagiosum treatment dermatologist jammu | 75 imp / 0 clk (pos 14.32) |
| `/treatments/paediatric-dermatology/` | Commercial / Clinical Guide | paediatric dermatology in jammu | child skin specialist jammu, paediatric dermatologist jammu | 475 imp / 5 clk (pos 6.52) |
| `/treatments/pigmentation-treatment/` | Commercial / Clinical Guide | pigmentation treatment in jammu | pigmentation treatment in jammu, dark spots dermatologist jammu | 289 imp / 3 clk (pos 6.81) |
| `/treatments/prp-gfc-hair-treatment/` | Commercial / Clinical Guide | prp gfc hair treatment in jammu | prp hair treatment jammu, gfc hair fall treatment jammu | 1246 imp / 18 clk (pos 7.49) |
| `/treatments/psoriasis-treatment/` | Commercial / Clinical Guide | psoriasis treatment in jammu | psoriasis treatment jammu, scalp psoriasis dermatologist jammu | 248 imp / 1 clk (pos 8.3) |
| `/treatments/q-switched-laser-toning/` | Commercial / Clinical Guide | q switched laser toning in jammu | q switched laser toning jammu, q switched laser toning dermatologist jammu | 267 imp / 5 clk (pos 6.11) |
| `/treatments/rf-skin-tightening/` | Commercial / Clinical Guide | rf skin tightening in jammu | rf skin tightening jammu, rf skin tightening dermatologist jammu | 242 imp / 8 clk (pos 6.32) |
| `/treatments/rosacea-treatment/` | Commercial / Clinical Guide | rosacea treatment in jammu | rosacea treatment jammu, rosacea treatment dermatologist jammu | 77 imp / 1 clk (pos 9.52) |
| `/treatments/scabies-treatment/` | Commercial / Clinical Guide | scabies treatment in jammu | scabies treatment jammu, scabies treatment dermatologist jammu | 30 imp / 0 clk (pos 12.17) |
| `/treatments/seborrheic-dermatitis-dandruff/` | Commercial / Clinical Guide | seborrheic dermatitis dandruff in jammu | dandruff treatment jammu, seborrheic dermatitis scalp doctor jammu | 213 imp / 0 clk (pos 10.24) |
| `/treatments/skin-abscess-incision-drainage/` | Commercial / Clinical Guide | skin abscess incision drainage in jammu | skin abscess incision drainage jammu, skin abscess incision drainage dermatologist jammu | 66 imp / 0 clk (pos 9.95) |
| `/treatments/skin-allergy-treatment/` | Commercial / Clinical Guide | skin allergy treatment in jammu | skin allergy treatment jammu, skin allergy treatment dermatologist jammu | 308 imp / 1 clk (pos 7.9) |
| `/treatments/skin-biopsy/` | Commercial / Clinical Guide | skin biopsy in jammu | skin biopsy jammu, skin biopsy dermatologist jammu | 112 imp / 0 clk (pos 7.47) |
| `/treatments/skin-cancer-screening/` | Commercial / Clinical Guide | skin cancer screening in jammu | skin cancer screening jammu, skin cancer screening dermatologist jammu | 76 imp / 0 clk (pos 8.8) |
| `/treatments/sti-std-treatment/` | Commercial / Clinical Guide | sti std treatment in jammu | sti std treatment jammu, sti std treatment dermatologist jammu | 153 imp / 4 clk (pos 6.86) |
| `/treatments/sun-damage-treatment/` | Commercial / Clinical Guide | sun damage treatment in jammu | sun damage treatment jammu, sun damage treatment dermatologist jammu | 26 imp / 0 clk (pos 7.31) |
| `/treatments/urticaria-hives-treatment/` | Commercial / Clinical Guide | urticaria hives treatment in jammu | urticaria hives treatment jammu, urticaria hives treatment dermatologist jammu | 92 imp / 2 clk (pos 6.79) |
| `/treatments/vitiligo-treatment/` | Commercial / Clinical Guide | vitiligo treatment in jammu | vitiligo treatment jammu, safed daag specialist jammu | 284 imp / 8 clk (pos 7.67) |
| `/treatments/wart-mole-skin-tag-removal/` | Commercial / Clinical Guide | wart mole skin tag removal in jammu | wart mole skin tag removal jammu, wart mole skin tag removal dermatologist jammu | 401 imp / 6 clk (pos 9.84) |
| `/treatments/white-hair-removal/` | Commercial / Clinical Guide | white hair removal in jammu | white hair removal jammu, white hair removal dermatologist jammu | 636 imp / 16 clk (pos 7.15) |
| `/treatments/xanthelasma-removal/` | Commercial / Clinical Guide | xanthelasma removal in jammu | xanthelasma removal jammu, xanthelasma removal dermatologist jammu | 167 imp / 8 clk (pos 14.72) |
