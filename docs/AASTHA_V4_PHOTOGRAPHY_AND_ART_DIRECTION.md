# AASTHA 2.0 — V4 ART-DIRECTION OVERHAUL
## Photography, Typography, Light-First Colour & Visual Identity Specification

- **Branch:** `antigravity/aastha-art-direction-v4` (branched from `2e71fcd`)
- **Isolated V4 Preview:** `http://127.0.0.1:8003/?prototype=art-direction-v4`
- **Typography Treatment Switchers:**
  - **Treatment A (Recommended Default — `Newsreader` + `Manrope`):** `http://127.0.0.1:8003/?prototype=art-direction-v4&type=A`
  - **Treatment B (Re-Art-Directed `Cormorant Garamond` + `Manrope`):** `http://127.0.0.1:8003/?prototype=art-direction-v4&type=B`
  - **Treatment C (`Instrument Serif` + `Plus Jakarta Sans`):** `http://127.0.0.1:8003/?prototype=art-direction-v4&type=C`
- **Preserved Prototypes (Untouched & Verified HTTP 200):**
  - `http://127.0.0.1:8003/?prototype=interactive-v3` (Interactive V3)
  - `http://127.0.0.1:8003/?prototype=living-skin` (Living Skin Editorial)
  - `http://127.0.0.1:8003/` (Working CMS Baseline)
  - `http://127.0.0.1:8003/?prototype=direction1` & `http://127.0.0.1:8003/?prototype=direction2`

---

## 1. Executive Summary of the Art-Direction Overhaul

Interactive V3 (`?prototype=interactive-v3`) proved that the homepage interactions—the clinical focus lens switcher, pauseable marquee, interactive concern explorer, and draggable treatment rail—function reliably. However, its visual execution relied on heavy nocturnal bordeaux (`#1A0810`), 3D isometric cube clipart (`visual-cues/*-512.webp`), giant background classification words (`FOLLICULAR`, `MELANOCYTIC`), floating specimen stamps, decorative anatomical pins (`[01]`–`[03]`), tilted frames, and a multiply colour wash over Dr. Cheena Langer’s portrait.

**Art Direction V4 (`?prototype=art-direction-v4`)** re-art-directs the entire homepage around four principles:
1. **Light-First Daylight Surfaces (`#F7F4ED` Warm Ivory & `#E9E0D5` Soft Stone):** Warm daylight surfaces dominate the experience, allowing skin tone, texture, and typography to breathe. Aastha Wine (`#722C46`) is reserved strictly for editorial accents, active indices, and primary consultation actions.
2. **Authentic, Visually Audited Photography & Honest Physician Framing:** Every 3D clipart cube has been removed from V4 and replaced with visually inspected, unbranded daylight photography of human skin, freckles, hair fibres, travertine stone, and apothecary vessels. Dr. Cheena Langer’s approved portrait (`596×900`) is presented upright at `253×382 px` CSS size (`< 50%` native width for Retina crispness) with **zero `mix-blend-mode`, zero colour overlay, zero rotation, and zero overlapping stamps**.
3. **Bespoke Literary Serif & Humanist Sans Typography:** Three self-hosted SIL Open Font License 1.1 pairings (`Newsreader + Manrope`, re-art-directed `Cormorant Garamond + Manrope`, and `Instrument Serif + Plus Jakarta Sans`) were implemented and captured on the exact same V4 hero for side-by-side comparison.
4. **Zero Decorative Slop:** Giant background words, specimen stamps, anatomical target pins, tilted frames, cursor spotlights, and dark background dominance have been completely eliminated.

---

## 2. Photography Moodboard & 18-Item Contact Sheet Manifest (Section 3)

Visual contact sheet image: `audit-artifacts/v4-art-direction-review/v4-contact-sheet.png`

Every candidate photograph downloaded during curation was visually inspected in full resolution before inclusion. Candidates displaying third-party cosmetic trademarks (`Act+Acre`, `Nécessaire`, `Curology`, `doTERRA`, `Estée Lauder`, `Origins`), spa mud brushes, dental chairs, or neon studio lighting were rejected and deleted from the repository.

| # | Category | Asset / Reference Name | Source URL | Photographer / Rights Holder | Intended Visual Role in V4 | Colour & Crop Characteristics | Licence Status & Commercial Usability on Aastha |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **01** | **Physician Portrait** | `dr-cheena-langer-approved.webp` | Local CMS Media (`/media/images/dr-cheena-langer-approved.max-596x900.format-webp.webp`) | **Aastha Skin & Dermato-Cosmetic Centre** (Dr. Cheena Langer) | V4 Hero Upright Physician Credential Card (`<= 255px` CSS width) | Native `596×900` vertical portrait; upright `253×382 px` display; zero blend mode, zero filter, zero tilt | ** Clinic-Owned & Approved.** Cleared for production use. Never retouch, recolour, or crop awkwardly. |
| **02** | **A. Authentic Skin & Portraits** | `skin-natural-light.jpg` | `https://unsplash.com/photos/QXevDflbl8A` (`photo-1544005313-94ddf0286df2`) | **Stefan Stefancik** (Unsplash) | Concern Explorer Spread `01` (`Acne & Scars`) & Treatment Folio `I` | Warm golden-hour natural daylight, soft skin tone, `4:5` vertical portrait crop | ** Unsplash License.** Free for commercial & editorial web use without attribution; captioned honestly as editorial mood study, never implied as an Aastha patient. |
| **03** | **A. Authentic Skin & Portraits** | `skin-warm-profile.jpg` | `https://unsplash.com/photos/bQE0J0b26RQ` (`photo-1531746020798-e6953c6e8e04`) | **Jimmy Fermin** (Unsplash) | Hero Lens `02` (`Pigment & Tone`) & Concern Spread `02` (`Pigmentation & Melasma`) | Warm terracotta-blush background (`#E8C8BC`), natural facial freckles, unretouched pores, `4:5` close-up | ** Unsplash License.** Free for commercial web use; captioned as *Editorial mood study · Not a patient outcome*. |
| **04** | **A / C. Skin & Epidermal Detail** | `skin-freckles-closeup.jpg` | `https://unsplash.com/photos/b1Hg7QI-zcc` (`photo-1509967419530-da38b4704bc6`) | **Jabari Timothy** (Unsplash) | V4 Hero Default Study (`01 Acne & Texture`) & Treatment Folio `II` (`Pigment & Melasma`) | Intimate close-up of natural freckles across nose, cheeks, and bare shoulders in warm daylight | ** Unsplash License.** Free for commercial web use; captioned as *Editorial mood study*. |
| **05** | **B. Hair & Scalp** | `hair-crown-sunlight.jpg` | `https://unsplash.com/photos/WXmHwPcFamo` (`photo-1522337360788-8b13dee7a37e`) | **Adam Winger** (Unsplash) | Hero Lens `03` (`Hair & Scalp`) & Concern Spread `03` (`Hair Fall & Scalp`) | Warm blush-stone backdrop with sunlit hair fibre and crown texture study | ** Unsplash License.** Free for commercial web use; captioned as *Editorial mood study*. |
| **06** | **B. Hair & Scalp** | `hair-dark-texture.jpg` | `https://unsplash.com/photos/6W4F62sN_yI` (`photo-1519699047748-de8e457a634e`) | **Ayo Ogunseinde** (Unsplash) | Treatment Folio `III` (`Hair Fall & Transplant Restoration`) | Warm editorial study highlighting natural dark hair density, volume, and luminous skin | ** Unsplash License.** Free for commercial web use; captioned as *Editorial mood study*. |
| **07** | **D. Clinical Spaces & Calm Architecture** | `space-travertine-daylight.jpg` | `https://unsplash.com/photos/rEJxpBskj3Q` (`photo-1507652313519-d4e9174996dd`) | **Roberto Nickson** (Unsplash) | Concern Spread `04` (`Calm Medical Skin`) & Treatment Folio `IV` (`Eczema & Psoriasis`) | Minimalist warm travertine stone architecture, natural overhead skylight, and calm botanical greenery | ** Unsplash License.** Free for commercial web use; represents calm barrier dermatology atmosphere (not claimed as Jammu clinic interior). |
| **08** | **E. Art-Directed Still Lifes** | `still-amber-apothecary.jpg` | `https://unsplash.com/photos/513dBrMJ_5w` (`photo-1608571423902-eed4a5ad8108`) | **Nataliya Melnychuk** (Unsplash) | Concern Spread `05` (`Precision Laser Care`) & Treatment Folio `V` (`Medical Laser Hair Reduction`) | Unbranded amber apothecary dropper on warm wood pedestal with directional palm-leaf sunlight shadow | ** Unsplash License (Visually Verified Unbranded).** Zero third-party logos; safe for commercial web use. |
| **09** | **C / E. Textures & Formulation Still Lifes** | `still-linen-eucalyptus.jpg` | `https://unsplash.com/photos/d2w-_1LJioQ` (`photo-1617897903246-719242758050`) | **Nataliya Melnychuk** (Unsplash) | Concern Spread `06` (`Restrained Aesthetics`) & Treatment Folio `VI` (`Injectable & Collagen Care`) | Unbranded glass dropper on warm wooden disc over natural white linen with eucalyptus leaf | ** Unsplash License (Visually Verified Unbranded).** Zero third-party logos; safe for commercial web use. |
| **10** | **A. Prompt Benchmark — Skin Texture** | Muthia Ashifa Salsabella Freckle Study | `https://unsplash.com/photos/NXEi84bhtq0` | **Muthia Ashifa Salsabella** (Unsplash) | Prompt-specified art-direction benchmark for authentic pores, freckles, and natural skin traits | Tight macro crop across nose and cheeks showing real skin texture without beauty retouching | ** Unsplash License.** Documented benchmark; usable under Unsplash License when captioned as editorial mood imagery. |
| **11** | **A. Prompt Benchmark — Intimate Portrait** | Yara Amaral Close-Up Freckle Portrait | `https://unsplash.com/photos/C08I6jjfnxE` | **Yara Amaral** (`@yaraamaral`, Goioerê, Brazil / Unsplash) | Prompt-specified art-direction benchmark for human warmth and close-up portrait framing | Soft natural light close-up portrait highlighting freckles and calm eye contact | ** Unsplash License.** Documented benchmark; usable under Unsplash License when captioned as editorial mood imagery. |
| **12** | **Brand Benchmark (Skin Diagnostics)** | Typology Paris Diagnostic Photography | `https://www.typology.com/` | **Typology Paris** (Proprietary) | Visual benchmark for unretouched macro skin crops on warm stone (`#F6F5F2`) | Tight crop ratios, neutral daylight grading, clinical-yet-human skin literacy | **⚠️ Reference Only — Not Reusable.** Protected brand photography; studied strictly for composition and lighting direction. |
| **13** | **Brand Benchmark (Apothecary & Stone)** | Aesop Architectural & Vessel Photography | `https://www.aesop.com/` | **Aesop** (Proprietary) | Visual benchmark for warm ivory/stone surfaces, amber glass refraction, and quiet captions | Warm parchment (`#F6F5E8`), travertine stone, disciplined typographic margins | **⚠️ Reference Only — Not Reusable.** Protected brand photography; studied strictly for surface and still-life restraint. |
| **14** | **Brand Benchmark (Organic Daylight)** | Ffern Seasonal Archive Photography | `https://ffern.co/` | **Ffern** (Proprietary) | Visual benchmark for natural sunlight shadows, botanical textures, and literary serif hierarchy | Warm cream/stone daylight, tactile paper feeling, calm storytelling | **⚠️ Reference Only — Not Reusable.** Protected brand photography; studied strictly for atmosphere and pacing. |
| **15** | **Brand Benchmark (Editorial Pacing)** | Kinfolk Magazine Portrait Diptychs | `https://www.kinfolk.com/` | **Kinfolk** (Proprietary) | Visual benchmark for asymmetric two-image hero diptychs and generous daylight whitespace | Pairing a large atmospheric study with a smaller offset portrait plate | **⚠️ Reference Only — Not Reusable.** Studied strictly for layout rhythm and diptych proportion. |
| **16** | **Brand Benchmark (Clinical Authority)** | Augustinus Bader Clinical Luxury | `https://augustinusbader.com/` | **Augustinus Bader** (Proprietary) | Visual benchmark for pairing scientific/medical credentials with luminous human skin | Clean hairline grids, restrained accent colour, zero cartoon medical icons | **⚠️ Reference Only — Not Reusable.** Studied strictly for clinical luxury balance. |
| **17** | **Audited & Rejected Stock** | Branded Cosmetic Bottles (`Act+Acre`, `Nécessaire`, `Curology`, `doTERRA`) | Unsplash `photo-1608248543803-ba4f8c70ae0b`, `photo-1556228578-0d85b1a4d571`, etc. | Various Unsplash Contributors | **Rejected & Deleted** during V4 visual inspection | Displayed commercial cosmetic brand names on bottles | **❌ Rejected.** Never use stock photos showing third-party cosmetic trademarks on a medical dermatology site. |
| **18** | **Audited & Removed V3 Clipart** | 3D Isometric Clinical Cube Icons (`visual-cues/*-512.webp`) | Local `home/static/images/visual-cues/` | Previous V3 / OmniRush Asset Pack | **Removed from V4** Hero, Concern Explorer, and Treatment Folio Rail | Glossy 3D isometric medical cubes | **❌ Removed from V4.** Read as synthetic AI clipart and undermined human dermatological credibility. |

---

## 3. Light-First Colour System & Surface Architecture (Section 4)

V4 replaces V3’s dark bordeaux dominance (`#1A0810` / `#260D17`) with a **light-first daylight palette** where warm paper, stone, skin blush, and muted botanical sage carry 90%+ of the viewport, and Aastha Wine (`#722C46`) acts as a sharp editorial accent:

| Role | Token Name | Hex / Value | Contrast vs `#292425` Charcoal | Where Used in V4 |
| :--- | :--- | :--- | :--- | :--- |
| **Primary Daylight Surface** | `--v4-ivory` | `#F7F4ED` | **13.8 : 1** (WCAG AAA) | Hero Cover (`#v4-cover`), Concern Spread `01`, Treatment Folio Cards, Jammu Practice Colophon (`#v4-colophon`) |
| **Secondary Editorial Surface** | `--v4-stone` | `#E9E0D5` | **11.9 : 1** (WCAG AAA) | Typography Study Bar, Clinical Focus Switcher box, Marquee & Practice Strip (`#v4-marquee`), Treatment Folio Rail background (`#v4-treatments`) |
| **Natural Skin Blush** | `--v4-blush` / `--v4-blush-tint` | `#E8C8BC` / `#F3E4DE` | **11.6 : 1** (WCAG AAA) | Concern Spread `02` (`Pigmentation, Melasma & Uneven Tone`) atmospheric background |
| **Muted Botanical Sage** | `--v4-sage` / `--v4-sage-tint` | `#D4DDD2` / `#E8EEE6` | **12.1 : 1** (WCAG AAA) | Concern Spread `04` (`Eczema, Psoriasis & Sensitive Skin`) atmospheric background |
| **Warm Parchment** | `--v4-parchment` | `#F1EBE0` | **12.7 : 1** (WCAG AAA) | Concern Spread `05` (`Precision Laser Dermatology`) atmospheric background |
| **Primary Brand Accent** | `--v4-wine` | `#722C46` | **7.9 : 1** vs `#FFFFFF` (WCAG AAA) | Eyebrow indices, italic keyword accent (`living skin`), active tab fill, primary `Request Consultation` CTA, hairline accents |
| **Primary Ink** | `--v4-charcoal` | `#292425` | — | Display headlines, subheadings, doctor credentials, navigation controls |
| **Secondary Reading Ink** | `--v4-ink-muted` | `#564D4F` | **6.9 : 1** vs `#F7F4ED` (WCAG AA+) | Lead paragraphs, diagnostic narratives, branch addresses, captions |
| **Structural Hairline** | `--v4-hairline` | `rgba(41, 36, 37, 0.12)` | Crisp `1px solid` | Editorial grid dividers, card borders, pathway rows (zero glassmorphism, zero gradients, zero neon glows) |

---

## 4. Three Real Typography Treatments & 8-Criteria Evaluation (Section 5)

All three open-source typography treatments are self-hosted in `home/static/fonts/` with full copyright and SIL Open Font License 1.1 notices preserved in `home/static/fonts/OFL-LICENSES.txt`. Each treatment was rendered and captured on the **exact same V4 hero content and image**:

- **Treatment A (`v4-typography-A-newsreader.png`):** **`Newsreader`** (Display Serif, Production Type) + **`Manrope`** (Body/UI Sans) — `?prototype=art-direction-v4&type=A`
- **Treatment B (`v4-typography-B-cormorant.png`):** **`Cormorant Garamond`** (Re-art-directed Display Serif at weight `600`, tighter tracking `-0.016em`, upright roman discipline) + **`Manrope`** — `?prototype=art-direction-v4&type=B`
- **Treatment C (`v4-typography-C-instrument.png`):** **`Instrument Serif`** (Contemporary High-Contrast Editorial Display) + **`Plus Jakarta Sans`** (Geometric-Humanist Body/UI Sans) — `?prototype=art-direction-v4&type=C`

### Side-by-Side Comparison Across the 8 Required Criteria

| Evaluation Criterion | Treatment A: `Newsreader` + `Manrope` (★ Recommended) | Treatment B: `Cormorant Garamond` (Re-Art-Directed) + `Manrope` | Treatment C: `Instrument Serif` + `Plus Jakarta Sans` |
| :--- | :--- | :--- | :--- |
| **1. Editorial Sophistication** | **Exceptional.** Designed by Production Type specifically for literary long-form and cultural journals; sturdy serifs and generous x-height feel like a contemporary print monograph (*Kinfolk* / *The Gentlewoman*). | **High when disciplined.** Raising weight to `600` and removing V3’s every-other-word italics restores classical engraving poise, though still more traditional/ornate than `Newsreader`. | **High fashion/magazine flair.** Tall, condensed vertical stress feels like an indie fashion/beauty lookbook (*Byredo* / *Typology*). |
| **2. Medical Credibility** | **Highest.** Reads with calm, authoritative clinical literacy—warm and human without feeling theatrical or fragile. | **Moderate-High.** Classical Garamond proportions carry heritage authority, but delicate hairlines can feel slightly literary/decorative rather than clinical. | **Moderate.** High stroke contrast and condensed proportions feel slightly more cosmetic/editorial than medical. |
| **3. Distinctiveness vs Generic AI Serif Sites** | **Very Strong.** Avoids the overused default AI luxury template look (`Playfair` / thin half-italic `Cormorant` on dark backgrounds). | **Moderate.** Even re-art-directed, `Cormorant Garamond` is widely used across AI-generated luxury templates. | **Very Strong.** Distinctive contemporary poster-serif silhouette rarely seen on medical websites. |
| **4. Compatibility with Skin Photography** | **Ideal.** Optical proportions balance skin textures and portrait eyes without competing for attention or looking razor-thin against soft daylight crops. | **Good.** Works well with still lifes, though thin hairlines contrast sharply against soft skin gradients. | **Good.** Strong vertical rhythm pairs well with tall `4:5` portrait crops. |
| **5. Readability at Small & Medium Sizes** | **Excellent.** Built with optical size awareness; subheadings (`22px`–`28px`), pull-quotes, and concern index titles remain effortlessly legible. | **Fair-Good.** Requires weight `600` at smaller sizes (`18px`–`22px`) to prevent thin strokes from washing out on light ivory backgrounds. | **Good at display sizes (`36px+`), tighter at `18px`–`22px`** due to fixed `400` weight and condensed width. |
| **6. Performance & File Weight** | **Fast & Self-Hosted.** `newsreader-latin-roman.woff2` (`132 KB`) + `manrope-latin-variable.woff2` (`38 KB`), zero external Google Fonts network requests. | **Lightest.** Reuses existing `cormorant-garamond-latin.woff2` (`23 KB`) + `manrope-latin-variable.woff2` (`38 KB`). | **Very Light.** `instrument-serif-latin-roman.woff2` (`21 KB`) + `plus-jakarta-sans-latin.woff2` (`27 KB`). |
| **7. Mobile Appearance (`390×844`)** | **Cleanest wrapping.** Balanced character width prevents awkward 1-word orphans on `390px` mobile screens. | **Good.** Slightly wider ascenders/descenders require tight line-height (`1.02`) on mobile. | **Compact.** Condensed width fits more characters per line on mobile, though tall ascenders feel dense in multi-line headings. |
| **8. Compatibility with Clinic Schedules, Numbers & Buttons** | **Seamless.** `Manrope` provides crisp tabular numerals (`11:00 AM–3:00 PM`, `6:00 PM–8:00 PM`, `₹500`, `Reg. No. 9538`) that harmonize with `Newsreader`’s warm curves. | **Good.** `Manrope` handles all UI numerals cleanly alongside `Cormorant` headings. | **Very Good.** `Plus Jakarta Sans` has sharp, modern numerals and crisp button geometry. |

### Creative Director Recommendation
**Select Treatment A (`Newsreader` + `Manrope`) as the V4 default.** It delivers the strongest balance of **contemporary editorial craft** and **calm medical trustworthiness**, avoids the formulaic AI-luxury look of thin `Cormorant Garamond`, and remains legible across every heading scale from `56px` hero titles down to `19px` concern index tabs.

---

## 5. V3 Slop Removal & Re-Art-Directed Experience Architecture (Sections 6, 7, 8)

### What Was Removed from V3 (`Section 6`)
1. **Giant decorative background words (`FOLLICULAR`, `MELANOCYTIC`, `INFLAMMATORY`, `532 / 1064 NM`):** Completely removed.
2. **Floating circular specimen stamps & fake archival badges:** Completely removed.
3. **Decorative anatomical target pins (`[01]`–`[03]`) & pin-toggle overlays:** Completely removed.
4. **Tilted portrait frames (`rotate(-1.5deg)`) & blend-mode washes (`mix-blend-mode: multiply`):** Completely removed.
5. **Dark bordeaux/near-black page dominance (`#1A0810`):** Replaced with light-first daylight surfaces (`#F7F4ED` Warm Ivory, `#E9E0D5` Soft Stone, `#F3E4DE` Natural Skin Blush, `#E8EEE6` Muted Sage).
6. **3D isometric clinical cube clipart (`visual-cues/*-512.webp`):** Completely removed from V4 and replaced with visually inspected, unbranded photography.

### How the Re-Art-Directed First 4 Experiences Work Together (`Section 7 & 8`)
1. **Hero Cover (`#v4-cover`):**
   - Asymmetric 12-column daylight spread on Warm Ivory (`#F7F4ED`).
   - **Left Column (Cols 1–5):** Quiet issue header, upright `Newsreader` display headline (*"Dermatology that reads the living skin before it prescribes."*), concise dermatologist introduction, interactive 3-tab **Clinical Focus Study** (`01 Acne & Texture`, `02 Pigment & Tone`, `03 Hair & Scalp`), and high-contrast consultation CTAs (`Request Consultation`, `WhatsApp Reception · +91 70066 13362`, `₹500 consultation fee · 10-day follow-up`).
   - **Right Photographic Diptych (Cols 6–12):** Pairs a large `4:5` daylight skin/hair study plate (Cols 6–9, crossfading smoothly on lens selection) with an upright, unblended **Lead Dermatologist Credential Card** (Cols 10–12) showcasing Dr. Cheena Langer’s approved portrait (`253×382 px`, zero blend mode, zero filter, zero tilt) and verified J&K Medical Council Registration No. 9538.
2. **Marquee & Verified Practice Strip (`#v4-marquee`):**
   - Soft Stone (`#E9E0D5`) horizontal transition with a pauseable editorial ticker and a clean 3-column verified practice bar (`MBBS, MD Dermatology · Reg. No. 9538` | `Karan Nagar 11:00 AM–3:00 PM · Paloura 6:00 PM–8:00 PM` | `₹500 Consultation · Call 70066 13362 / 97966 76541`).
3. **Interactive Concern Explorer (`#v4-concerns`):**
   - 6 light-first editorial spreads whose background surface shifts subtly across Warm Ivory (`#F7F4ED`), Natural Skin Blush (`#F3E4DE`), Soft Stone (`#EFE9DF`), Muted Sage (`#E8EEE6`), Warm Parchment (`#F1EBE0`), and Linen Blush (`#F4EAE6`).
   - Selecting any concern updates the large `4:5` curated photograph, honest caption (`Editorial visual study · Not a patient outcome`), Dr. Cheena Langer’s diagnostic pull-quote, clinical overview, and 3 clickable CMS monograph pathways.
4. **Horizontal Treatment Folio Rail & Jammu Practice Colophon (`#v4-treatments` & `#v4-colophon`):**
   - Draggable Soft Stone rail of 6 Warm Ivory photographic folios (`Folio I`–`Folio VI`) with `7px` click-safe drag threshold and `Prev / Next` controls, followed by the two-branch Jammu consultation colophon (`Karan Nagar / Amphalla` and `Paloura Chowk`).

