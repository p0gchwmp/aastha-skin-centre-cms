# Aastha 2.0 progress

## 4 November 2026 — Signature Edition enrichment

The owner approved flagship `7f1d4e4` as the foundation and requested complete
enrichment. Active branch: `codex/aastha-flagship-enrichment`; rich preview is
`http://127.0.0.1:8013/?prototype=flagship-rich`. Foundation remains at
`?prototype=flagship`. See `AASTHA_FLAGSHIP_ENRICHMENT.md` for the chapter plan,
reference verification, photographic role matrix and motion architecture.
Generated review records hold the exact tested commit/results. Root V5 design
records remain historical authority for V5, not the active Signature Edition.
No production promotion, push or deployment is authorized.

## 1 November 2026 — complete flagship, local review

Current branch: `codex/aastha-flagship-homepage`, based on protected V5.1
`a67ae55e67fc147a1098ccc98064f115ff2f04ec`. The owner's flagship and resume
directives explicitly supersede the earlier two-screen approval boundary below.
All ten homepage chapters are implemented at `http://127.0.0.1:8011/?prototype=flagship`.
Older prototypes and public renderer defaults remain preserved. Nothing pushed
or deployed; approval is required before promotion, not completion of this local page.

The independent finish review accepts the candidate for isolated owner review.
Two material corrections: mobile inverse captions stay inside the wine field at
390/360px; exhibition emphasis honors keyboard input and global pause. Fresh
full-page evidence visits and decodes lazy media before capture. The production-style
review harness now includes the normal clinical-image derivative build; six
nonexistent old Direction1/2 illustration aliases are explicitly mapped in the
local-only storage backend without rewriting the archived templates.

See `docs/AASTHA_FLAGSHIP_DESIGN.md`, `docs/AASTHA_FLAGSHIP_STORYBOARD.md`,
`docs/AASTHA_FLAGSHIP_IMAGE_PROVENANCE.md` and `docs/AASTHA_FLAGSHIP_REVIEW.md`.
Exact final SHA, focused flag-off/flag-on test outcomes, browser evidence and matched
Lighthouse measurements are recorded by the portable review builder in
`audit-artifacts/flagship-review/technical-verification.json` and `git-checkpoint.json`.
Do not infer test success from this progress note. Real clinic/branch photography,
fuller verified CV material and production medical/creative approval remain pending.

The entries below are historical checkpoints.

**Updated:** 30 October 2026
**Working branch:** `antigravity/aastha-art-direction-v4`
**Current milestone:** Art-Direction Overhaul V4 (`?prototype=art-direction-v4` + `&type=A|B|C`) alongside Preserved Interactive V3 (`?prototype=interactive-v3`) and Preserved *Living Skin Editorial* (`?prototype=living-skin`)
**Previous checkpoints:** `2e71fcd` (Interactive V3 checkpoint), `8df898a` (pre-V3 working-tree checkpoint), `7fbbbf9` (*The Living Skin Editorial* protected baseline), `d7f6b7d` (Antigravity two-direction checkpoint), `a4d873d` (OmniRush handoff), `bbf5aba`
**Deployment status:** local-only; no Render or production changes

## 30 October 2026 (Part 2) — Art-Direction Overhaul V4 (`?prototype=art-direction-v4`)

Following the Creative Director's Art-Direction Overhaul brief critiquing V3's dark bordeaux dominance (`#1A0810`), 3D isometric clinical cube clipart (`visual-cues/*-512.webp`), giant decorative background words (`FOLLICULAR`, `MELANOCYTIC`), floating specimen stamps, decorative anatomical pins, tilted frames, and multiply washes on Dr. Cheena Langer's portrait, we branched `antigravity/aastha-art-direction-v4` from `2e71fcd` and built a light-first, photographic, typographically bespoke **Art Direction V4 (`http://127.0.0.1:8003/?prototype=art-direction-v4`)** while preserving all earlier versions untouched:

1. **18-Item Curated Photography Contact Sheet & Licensing Audit (`docs/AASTHA_V4_PHOTOGRAPHY_AND_ART_DIRECTION.md` + `audit-artifacts/v4-art-direction-review/v4-contact-sheet.png`):**
   - Visually inspected every downloaded candidate photograph before inclusion; rejected and deleted stock candidates showing third-party cosmetic trademarks (`Act+Acre`, `Nécessaire`, `Curology`, `doTERRA`) and removed all 3D cube clipart (`visual-cues/*-512.webp`) from V4.
   - Documented 18 items across Categories A–E: Dr. Cheena Langer's approved clinic portrait (`dr-cheena-langer-approved.webp`, `596×900` native -> rendered upright at `253×382 px` with zero blend modes, zero filters, zero tilt, and zero overlapping stamps), 8 visually verified unbranded Unsplash-licensed editorial photographs in `home/static/images/v4-editorial/`, prompt-referenced Unsplash benchmarks (`NXEi84bhtq0` by Muthia Ashifa Salsabella and `C08I6jjfnxE` by Yara Amaral), and 5 brand benchmarks (`Typology`, `Aesop`, `Ffern`, `Kinfolk`, `Augustinus Bader` — clearly labeled Reference Only / Not Reusable).
2. **Light-First Colour System (`Section 4`):**
   - Primary Warm Ivory (`#F7F4ED`), Soft Stone (`#E9E0D5`), Natural Skin Blush (`#E8C8BC` / `#F3E4DE`), Muted Botanical Sage (`#D4DDD2` / `#E8EEE6`), Warm Parchment (`#F1EBE0`), Aastha Wine accent (`#722C46`), and Soft Charcoal ink (`#292425`), achieving WCAG AA/AAA contrast across all surfaces with zero gradients, glassmorphism, or dark page dominance.
3. **Three Self-Hosted Open-Source Typography Treatments (`Section 5`):**
   - Self-hosted WOFF2 fonts in `home/static/fonts/` with full copyright and SIL Open Font License 1.1 texts in `home/static/fonts/OFL-LICENSES.txt`.
   - Tested and captured on the exact same V4 hero (`1440×900`):
     - **Treatment A (Recommended Default — `?prototype=art-direction-v4&type=A`):** `Newsreader` + `Manrope` (`v4-typography-A-newsreader.png`)
     - **Treatment B (`?prototype=art-direction-v4&type=B`):** Re-art-directed `Cormorant Garamond` (weight `600`, upright roman discipline) + `Manrope` (`v4-typography-B-cormorant.png`)
     - **Treatment C (`?prototype=art-direction-v4&type=C`):** `Instrument Serif` + `Plus Jakarta Sans` (`v4-typography-C-instrument.png`).
4. **Re-Art-Directed First 4 Homepage Experiences (`prototype_v4.html`, `editorial-v37-v4.css`, `editorial-v37-v4.js`):**
   - **Hero Cover (`#v4-cover`):** Asymmetric 12-column Warm Ivory spread pairing composed display typography, interactive 3-lens switcher (`01 Acne & Texture`, `02 Pigment & Tone`, `03 Hair & Scalp`), and consultation CTAs with an editorial photographic diptych (large `4:5` daylight skin/hair study + upright Lead Dermatologist Credential Card).
   - **Marquee & Practice Strip (`#v4-marquee`):** Soft Stone (`#E9E0D5`) pauseable typographic ticker + 3-column verified practice bar (`MBBS, MD Dermatology · Reg. No. 9538`, `Karan Nagar 11:00 AM–3:00 PM · Paloura 6:00 PM–8:00 PM`, `₹500 Consultation · 10-day follow-up included`).
   - **Interactive Concern Explorer (`#v4-concerns`):** 6 light-first atmospheric spreads (`01 Acne & Scars` through `06 Restrained Aesthetics`) with curated photography, honest captions (`Editorial visual study · Not a patient outcome`), dermatologist pull-quotes, and 3 clickable CMS monograph pathways per concern.
   - **Horizontal Treatment Folio Rail & Jammu Colophon (`#v4-treatments` & `#v4-colophon`):** Draggable Soft Stone rail of 6 Warm Ivory photographic folios (`7px` drag threshold + `Prev / Next` + `01 / 06` counter) and two-branch Jammu consultation colophon.

### Files added or updated in V4
- `docs/AASTHA_V4_PHOTOGRAPHY_AND_ART_DIRECTION.md`
- `home/templates/home/editorial_v37/prototype_v4.html`
- `home/static/css/editorial-v37-v4.css`
- `home/static/js/editorial-v37-v4.js`
- `home/static/fonts/OFL-LICENSES.txt` + WOFF2 font files (`newsreader-*`, `instrument-serif-*`, `plus-jakarta-sans-*`)
- `home/static/images/v4-editorial/` (8 visually verified unbranded editorial photographs)
- `home/templates/home/home_page.html` & `home/templates/home/editorial_v37/prototype_switcher.html`
- `home/test_editorial_v37.py`
- `tools/capture_v4_art_direction.cjs`
- `audit-artifacts/v4-art-direction-review/` & `audit-artifacts/v4-art-direction-review.zip`

## 30 October 2026 (Part 1) — Interactive V3 (*Skin, Seen Differently*) & Three-Way Comparison Gate

Following the Creative Director's V3 brief and the owner's direction to **preserve *The Living Skin Editorial* (`?prototype=living-skin`) as a protected creative baseline** while exploring a bolder, Drink-NIRO-inspired interactive alternative on an isolated branch (`antigravity/aastha-interactive-v3`), we completed:

1. **Stage 1 — Real Reference Deconstruction (`docs/AASTHA_V3_REFERENCE_DECONSTRUCTION.md`):**
   - Probed **Drink NIRO** (`https://www.allthingsniro.com/`) and the **Original Aastha Editorial Concept** (`https://aastha-editorial-concept-preview.onrender.com/`) in Playwright, capturing NIRO's real interactive states (`niro-1-opening.png`, `niro-3-clicked-drink.png`, `niro-5-clicked-story.png`, `niro-6-drink-scrolled.png`) and the Original Concept's concern explorer and draggable rail (`concept-1-opening-1440x900.png` through `concept-5-treatment-rail.png`). Documented `allthingswtf.com`'s `ERR_CONNECTION_RESET` honestly without inventing observations.
2. **Stage 2 — 5-Frame Visual Storyboard (`docs/AASTHA_V3_EXPERIENCE_STORYBOARD.md` + `audit-artifacts/v3/v3-experience-storyboard-5-frames.png`):**
   - Designed and rendered a 5-frame storyboard mapping the cover opening, transition pulse, default concern index, active concern transformation (including Nocturne mode), and draggable treatment exhibition lead-in.
3. **Stage 3 & 4 — Interactive V3 Browser Prototype (`http://127.0.0.1:8003/?prototype=interactive-v3`):**
   - **Experience 01 — Nocturnal Cover (`#ssd-cover`):** Deep bordeaux-to-espresso cover (`#1A0810`) with 3-plane spatial layering: Plane 1 giant serif classification word (`FOLLICULAR` / `MELANOCYTIC` / `TRICHOLOGY`), Plane 2 tilted archival portrait plate of Dr. Cheena Langer (`337px` rendered width from the `340×514` / `596×900` approved WebP with `mix-blend-mode: multiply` over warm rag paper), and Plane 3 interactive Specimen Stamp (`[data-ssd-lens-img]`) controlled by the **Interactive Clinical Lens** switcher (`[data-ssd-lens-btn]`).
   - **Experience 02 — Kinetic Editorial Transition (`#ssd-pulse`):** Running deep wine service marquee with `Pause / Resume` (`[data-ssd-marquee-toggle]`), scroll-linked outline watermark (`[data-ssd-watermark]`), and 4-column interactive provenance ledger with cursor spotlight and one-time count-up.
   - **Experience 03 — The Skin Index (`#ssd-skin-index`):** Full-bleed color-shifting stage (`data-active-concern="acne|pigmentation|hair|medical|laser|aesthetic"`, including **Nocturnal Espresso-Wine Dark Mode for `05 Laser Dermatology`**), pairing 6 monumental typographic rows (`[data-ssd-concern]`) + mobile sticky ribbon (`[data-ssd-ribbon]`) with a **Drink-NIRO-inspired 3-Plane Protagonist Stage** (giant background classification word, foreground `240×240` tilted specimen plate with 2 interactive anatomical callout pins `[data-ssd-pin="1|2"]`, edge-peeking `Next Domain` oval stamp `[data-ssd-next-stamp]`, and 3 interactive symptom chips `[data-ssd-chip="1|2|3"]`).
   - **Experience 04 Lead-In (`#ssd-exhibition` & `#ssd-consult`):** Click-safe draggable horizontal treatment exhibition (`[data-ssd-drag-rail]`) with `Prev`/`Next` controls, live `01 / 06` counter, and verified Jammu clinics colophon.
4. **Preservation of All Earlier Variants:**
   - `http://127.0.0.1:8003/` — Baseline CMS v37 (`HTTP 200`)
   - `http://127.0.0.1:8003/?prototype=living-skin` — Protected *The Living Skin Editorial* (`HTTP 200`, untouched)
   - `http://127.0.0.1:8003/?prototype=interactive-v3` — New *Interactive V3: Skin, Seen Differently* (`HTTP 200`)
   - `http://127.0.0.1:8003/?prototype=direction1` & `/?prototype=direction2` — Earlier Antigravity prototypes (`HTTP 200`)

### Files added or updated in this milestone

- `docs/AASTHA_V3_REFERENCE_DECONSTRUCTION.md`
- `docs/AASTHA_V3_EXPERIENCE_STORYBOARD.md`
- `home/templates/home/editorial_v37/prototype_v3.html`
- `home/static/css/editorial-v37-v3.css`
- `home/static/js/editorial-v37-v3.js`
- `home/templates/home/home_page.html`
- `home/templates/home/editorial_v37/prototype_switcher.html`
- `home/templates/home/editorial_v37/prototype_direction1.html`
- `home/templates/home/editorial_v37/prototype_direction2.html`
- `tools/capture_v3_skin_seen_differently.cjs`

**STOP GATE:** Stopping for three-way comparison review (Original Editorial Concept vs. Preserved Living Skin Editorial vs. Interactive V3) by the owner and ChatGPT.

## 29 October 2026 — The Living Skin Editorial (First Two Screens Gate)

Following the owner's rejection of the two earlier boxed prototypes (*The Living Clinical Atlas* `?prototype=direction1` and *The Bordeaux Monograph* `?prototype=direction2`), we created an isolated branch (`antigravity/living-skin-editorial-v1`) and implemented **The Living Skin Editorial** (`http://127.0.0.1:8003/?prototype=living-skin`), scoped strictly to the **first two screens (three connected experiences)**:

1. **Experience A — Cover Hero (`.lse-cover`):**
   - Replaces rectangular 50/50 split boxes with an overlapping 12-column editorial magazine cover on warm rag paper (`#F4EFE6` + SVG `feTurbulence` micro-grain).
   - Monumental `Cormorant Garamond` display typography (`Every skin / carries a story. / Read it first.`) spans columns 1–7 (`z-index: 4`) and overlaps the orbital geometry of the portrait stage.
   - Integrates the real approved Dr. Cheena Langer portrait (`dr-cheena-langer-approved.webp`, rendered at `<=352px` display width / `370×558` natural rendition so it is never upscaled beyond its `596×900` source) using `mix-blend-mode: multiply` over a warm radial paper plinth (`#FFFDF9 → #F4EFE6 → #E5DACB`), dissolving the harsh `#FFFFFF` studio backdrop into the rag paper without altering any facial pixels.
   - Right-hand marginalia column (columns 10–12) presents Dr. Cheena Langer's consultation philosophy, direct `Book Consultation` (`/book-appointment/`) and `WhatsApp Clinic` CTAs, and verified branch consultation windows (`Karan Nagar 11:00 AM–3:00 PM`, `Paloura Chowk 6:00 PM–8:00 PM`).
2. **Experience B — Kinetic Editorial Transition (`.lse-transition`):**
   - Scroll-linked giant outline serif watermark (`Diagnosis before intervention · Evidence before procedure`) translates horizontally with scroll (`--lse-watermark-shift`).
   - Deep wine (`#731C3A`) serif service marquee with gold diamond separators and an accessible `Pause / Resume` toggle (`[data-lse-marquee-toggle]`).
   - Unboxed 4-column hairline clinical provenance strip (`20+` years in clinical medicine, `MD` Dermatology, Venereology & Leprology, `2` centres in Jammu `10:00 AM–8:00 PM`, `₹500` consultation with same-day slot confirmation).
3. **Experience C — Signature Concern Explorer (`#lse-concerns` / `.lse-stage`):**
   - Eliminates boxed tab buttons and cards in favor of six monumental full-bleed typographic concern rows (`01 Acne & Breakouts` through `06 Lasers & Pro-Ageing`) separated by hairline rules.
   - Hover-intent dwell (`160ms`), click, or keyboard arrow keys shift the entire spread's ambient paper wash (`--stage-wash`), italic whisper subtitle, pinned sculptural specimen study (`visual-cues/*-512.webp`), clinical pull-quote, and 3 interactive symptom-refinement chips (`[data-lse-chip]`) that dynamically update the clinical micro-note and real Wagtail route link.
   - Preserves crawlable Wagtail condition/treatment links below the stage and honors `@media (prefers-reduced-motion: reduce)`.

### Files added or updated in this milestone

- `home/templates/home/editorial_v37/prototype_living_skin.html`
- `home/templates/home/editorial_v37/prototype_switcher.html`
- `home/templates/home/home_page.html`
- `home/static/css/editorial-v37-living-skin.css`
- `home/static/js/editorial-v37-living-skin.js`
- `tools/capture_living_skin.cjs`

**STOP GATE:** Stopping after the first two screens for owner and ChatGPT visual review before building the remaining homepage sections (Treatment Atelier, Process Story, Doctor Feature, Two Jammu Centres, and Consultation Footer).

## Previous milestone (27 October 2026)

Milestone C is now narrowed to the homepage hero. The concept preview remains the
minimum visual reference, and the workflow is now permanently one section at a
time: compare, improve, test, capture evidence, receive owner approval, then move
to the next section. The concern explorer, treatment rail, doctor section,
locations, footer and other page families were not redesigned in the current hero
pass. The legacy rollback renderer remains intact.

## 27 October 2026 — restore the running editorial line

Owner-authorized scope: hero → service marquee → existing clinic facts only.
Starting tree contained only the two intentionally untracked evidence directories.
Local concept reference HEAD: `9b449c4`. Read `concept/index.html` and both
`assets/css/editorial-concept-v{1,2}.css` / `assets/js/editorial-concept-v{1,2}.js`.
The live reference also loads an experience bundle and v26; its rendered hero
differs from the raw local v1 HTML. Screenshots therefore use the actual live
benchmark, while the marquee implementation derives from the inspected v2 code.

### Review discipline and design decision

Read the official [Impeccable README](https://github.com/pbakaus/impeccable) and
`skill/reference/{critique,bolder,animate,polish,layout,typeset,audit}.md`, plus
the [Hallmark README](https://github.com/Nutlope/hallmark) and
`skills/hallmark/references/{redesign,gates}.md` as reference material. Neither
tool was installed or executed; this is not a claimed formal linter certification.

Applied: amplify the incumbent identity, preserve content/wiring, compare real
browser output, and give continuous motion user control. Kept the established
Cormorant/Manrope pairing, italic hero, wine palette and approved portrait.
External blanket rules about eyebrows, serif palettes or word budgets did not
override the owner's brand. No new images, claims, libraries, hooks or fonts.

Motion thesis: one continuous line introduces the breadth of care, connecting
the portrait's personal welcome to the clinic facts. The strip uses the concept's
two-set translation and gold separators, a solid deep wine surface and a slower
48-second linear cycle (original: 30 seconds). No entrance delay, fades, bounce,
scroll hijacking or new decoration. Informational categories avoid moving link
targets; the established concern explorer remains the navigation destination.

### Interaction preservation inventory

Status combines source inspection with bounded browser probes, not assumed intent.

| Experience / original source | CMS status and evidence | Next action |
|---|---|---|
| Service marquee — v2 JS lines 4–18; v2 CSS lines 8–15 | **Missing → restored here.** Exactly one strip directly after hero; six existing care categories. | Review this milestone. |
| Scroll-progress line — v1 JS lines 4–17 | **Preserved and working.** One `.v37-progress`; measured width changes with scroll. The care-process progress is separate and local to that story. | Keep; no duplicate indicator added. Existing global line animates width, a later optimization opportunity. |
| Statistics count-up / hover — v2 JS lines 20–45; CSS lines 75–77 | **Missing / visually weakened.** Concept's 20+ and 2 count once; CMS retains static facts and a Motion entrance, with smaller figures and no count-up. | Priority 3: deliberate facts entrance; retain final text and verified values. |
| Section reveals — v1 `[data-reveal]` | **Superseded in part.** Motion 13.4 owns selected facts, rail and process entrances; text is present before motion. Many original section-wide reveals are absent. | Keep selective sequencing; don't reinstate blanket fade-ins. |
| Treatment drag rail — v1 JS lines 33–89 | **Present but degraded.** In desktop probe, mouse drag ended at scrollLeft 0; Next moved to 300px. Keyboard/native scrolling implementations exist; this probe does not certify touch dragging. | Priority 1: diagnose actual drag, then image-led composition and existing contrast/ARIA debt. No fix in this milestone. |
| Concern explorer — v1 JS lines 91–110 | **Working, visually weakened.** Click changed to Pigmentation; ArrowDown selected Hair fall. CMS adds roving tabs, live panel, swipe logic and Motion state swaps. Original background changes are absent. Hover-only selection is replaced by deliberate click/keyboard selection. | Priority 2: restore meaningful visual differentiation without arbitrary gradients or accidental hover selection. |
| Area-specific route finder — v2 JS lines 47–121 | **Preserved / improved semantics.** Scalp updates options and leads to `/treatments/hair-fall-treatment/`; live result and real public routes. | Keep; no restoration needed. |
| Process story — v2 JS lines 123–138 | **Preserved with richer implementation.** Plan button sets `aria-current="step"`; measured story progress 0.650. Native scroll, local progress, gentle text motion. | Keep; later choreography review only. |
| Hover / pointer detail — v1 buttons and ruled links; v2 panels | **Partly preserved.** CMS has portrait hover, card/pin hover and Motion pointer feedback. Some original link/column shifts and spotlight effects are absent. | Evaluate useful feedback individually; no blanket restoration. |
| Clinic branch switch — v1 JS lines 112–129 | **Replaced.** Live concept has two tabs; CMS shows two complete branch cards, removing the need to switch to compare. Historical reason for replacement is not inferred. | Preserve working branch facts/links pending owner review. Do not import stale v1 hours. |
| Section dock / cursor cue — v2 CSS lines 79–86 | **Source-only in v2:** these selectors are not mounted by v1/v2 JS or found under those names on live homepage. Later v3 supplies a separate side index visible in the concept. CMS has no matching side index. | Low priority: assess discoverable chapter navigation; don't revive tiny unlabeled dots or decorative cursor effects. |
| Explore and quick actions — later concept layers | **Preserved.** CMS Ctrl+K opens one dialog; call/WhatsApp/booking remain available. | Keep. |
| FAQ / timeline / symptom chips — v1/v2 shared source | Original homepage FAQ exists; current CMS homepage has no equivalent FAQ block. Timeline/pattern/symptom handlers also serve other page families, not proof of missing homepage content. | Separate content/page-family approval; not automatically restore every shared handler. |

### Exact implementation changes

- `home/templates/home/editorial_v37/homepage.html`: server-rendered list between
  hero and facts; real categories already named in existing clinical copy; hidden
  enhancement control. No route, medical copy, CMS field or revision changes.
- `home/static/css/editorial-v37-home.css`: scoped `.v37-marquee` / original
  `.marquee-track`, `.marquee-set`, `.marquee-item` structure; running
  strip (approximately 63–73px in captures), 88px pause target, inverse palette,
  focus ring, seamless transform only.
  Reduced motion wraps the complete original list; duplicate/control disappear.
- `home/static/js/editorial-v37-home.js`: guarded one-time enhancement; one inert,
  aria-hidden visual clone, explicit Pause/Resume, visibility observer and live
  reduced-motion preference listener. User pause persists through focus/hover
  changes; loops suspend offscreen or in a hidden document. Without enhancement,
  the single list is horizontally scrollable and no dead button appears.
- `tools/check_service_marquee.cjs`: reusable real-browser regression checks using
  the existing Playwright/axe installation, optionally resolved via `NODE_PATH`.
- This document and `docs/AASTHA_2_0_NEXT_SESSION.md`: inventory and review gate.

### Verification and evidence

- Focused Django homepage/editorial/contrast suite: **38 tests passed with flag 1**
  and separately **38 passed with flag 0** (focused rollback checks, not the full
  legacy suite). Existing templates compiled through those tests and local render.
- Node syntax check and Vite build passed (8.2.2, 2192 modules); no dependency changes.
- Playwright: moving, hover pause, focus pause, keyboard and emulated touch
  Pause/Resume, offscreen pause, loop boundary, duplicate initialization, live
  reduced motion, all six labels visible, fallback without external scripts,
  exactly one global progress line. Browser load CLS 0 in both test viewports.
- Recorded speed approximately 36px/s desktop / 26px/s mobile; loop boundary
  difference <0.04px. Reviewed sequential rendered frames and static captures;
  real-device frame-rate testing remains unperformed.
- Axe: 0 detected violations for marquee moving/paused/reduced and for the
  initial full-page reduced-motion states. Incomplete contrast checks remain on
  hero gradient text, decorative separator glyphs and offscreen content; existing
  `.v37-rail-controls` ARIA incomplete also remains. This is not full-site AA signoff.
- No page overflow at 320, 390, 768, 1024, 1920 or 2560px; each repeat fills at
  least the visible window. Native keyboard focus remains visible.
- Matched local mobile Lighthouse: **74 → 75**, LCP **4993 → 4978ms**; no meaningful
  LCP improvement claimed. CLS **0 → 0.000576**, attributed by Lighthouse to the
  existing hero font swap. Desktop after: **99**, LCP **974ms**, CLS **0.011583**,
  likewise attributed to hero fonts. All remain below the CLS 0.1 budget.
  Mobile LCP still fails 2500ms. Single-run lab samples, not field performance.
- Lighthouse initially could not discover Chrome; supplied the existing
  Playwright Chromium via `CHROME_PATH`, without installing a browser.

Evidence stays local/untracked:

```text
audit-artifacts/marquee-review.html              # side-by-side review + videos
audit-artifacts/marquee-{concept,cms}-{desktop,mobile}-transition.png
audit-artifacts/marquee-{concept,cms}-{desktop,mobile}.webm
audit-artifacts/marquee-cms-{desktop,mobile}-{paused,reduced}.png
audit-artifacts/marquee-before-{desktop,mobile}-transition.png
audit-artifacts/marquee-check/results.json
audit-artifacts/marquee-check/desktop-motion-contact-sheet.png
audit-artifacts/marquee-interaction-inventory.json
audit-artifacts/marquee-{before,after}-mobile-lighthouse.json
audit-artifacts/marquee-after-desktop-lighthouse.json
```

Preview: `http://127.0.0.1:8001/`; comparison and recordings:
`http://127.0.0.1:8002/marquee-review.html`. Screenshots match 1440×1000 and
390×844, with the hero boundary at 48% of the viewport to expose following facts.
The raw local concept v1 HTML was not substituted for the live visual benchmark.

**STOP:** owner review of this transition first. Recommended next order: treatment
rail interaction repair; concern-state visual identity; restrained facts entrance;
then chapter navigation assessment. None is authorized by this checkpoint.

## 25 October 2026 — hero refinement checkpoint

### Branch and change boundaries

- Branch: `omnirush/website-renovation`.
- HEAD at the start of this checkpoint: `8e0b0b3`; verified hero source checkpoint:
  `f798f85`.
- No staged changes at checkpoint start; all implementation changes were in the
  working tree and were preserved.
- Production `main`, Render staging, DNS, deployment settings, databases,
  credentials and billing were not touched.
- `audit-artifacts/` and `.lighthouseci/` are intentionally untracked and must
  remain local evidence only.
- The temporary Playwright/Lighthouse installation remains outside the repository
  at `C:\Users\GIGABYTE\AppData\Local\Temp\agent-tmp\aastha-playwright`.

### Hero changes completed

- Replaced the CMS hero proposition with the concept-aligned, medically credible
  headline **“Dermatology, with clarity.”** while keeping the approved doctor-led
  supporting copy and working booking/concern links.
- Removed the extra hero index, stamp and decorative framing from the visible
  composition; retained the meaningful clinic caption and approved portrait.
- Matched the concept's two-column desktop and stacked mobile proportions:
  66px editorial header, generous left-side whitespace, wide portrait panel,
  two-line display headline, gold primary CTA and quiet outlined secondary CTA.
- Scoped the homepage header refinement to v37: the heavy utility topbar is hidden
  on the homepage, the Explore control is quiet, and the Book control remains
  prominent and gold. Other v37 page families keep the shared shell treatment.
- Changed the hero to uncropped, self-hosted WebP Wagtail renditions using the
  genuine approved portrait (`max-420x900` / `max-596x900`) with responsive
  `srcset`, `sizes`, intrinsic dimensions, eager loading and a matching preload.
- Kept the existing Motion 13.4 runtime and reduced-motion behavior. The hero
  remains server-rendered; no new animation dependency was introduced.
- Self-hosted the Latin Cormorant Garamond and Manrope font files so the v37 hero
  no longer depends on Google Fonts at runtime.
- Kept `personalised-plan-512.webp` out of the hero path and verified it is absent
  from the rendered homepage.

### Source files changed or added

Tracked modified source files:

```text
aastha_cms/templates/base.html
frontend/src/motion-runtime.js
home/static/css/editorial-v37-dark-final.css
home/static/css/editorial-v37-home.css
home/static/css/editorial-v37-pretty-a11y.css
home/static/css/editorial-v37-shell.css
home/static/js/editorial-v37-home.js
home/static/js/editorial-v37.js
home/static/js/site.js
home/templates/home/editorial_v37/homepage.html
home/templates/home/home_page.html
home/templates/home/partials/editorial_v37_assets.html
home/test_editorial_v37.py
```

New intentional source/test files:

```text
home/static/fonts/cormorant-garamond-latin.woff2
home/static/fonts/manrope-latin-variable.woff2
home/test_homepage_interactions.py
home/test_homepage_performance.py
```

Generated/untracked files deliberately excluded from commits:

```text
.lighthouseci/
audit-artifacts/
home/static/ui/  # generated Vite output; repository ignore rules apply
```

### Verification record

Successful checks on the current implementation:

```text
DJANGO_SETTINGS_MODULE=aastha_cms.settings.quality AASTHA_EDITORIAL_V37=1 PUBLIC_SITE_URL= SECRET_KEY=quality-gate-only-not-for-production ".venv/Scripts/python.exe" manage.py test home.test_homepage_performance home.test_homepage_interactions home.test_editorial_v37 home.test_accessibility_contrast
Ran 38 tests in 1.661s — OK

DJANGO_SETTINGS_MODULE=aastha_cms.settings.quality AASTHA_EDITORIAL_V37=1 PUBLIC_SITE_URL= SECRET_KEY=quality-gate-only-not-for-production ".venv/Scripts/python.exe" manage.py check
System check identified no issues (10 silenced).

node --check home/static/js/site.js && node --check home/static/js/editorial-v37.js && node --check home/static/js/editorial-v37-home.js && node --check home/static/js/editorial-v37-index.js
passed

npm --prefix frontend run build
passed — Vite 8.2.2, 2192 modules transformed

git diff --check
passed — only expected Windows LF/CRLF conversion warnings
```

`make test` was attempted as requested but cannot run on this Windows workstation:
`/usr/bin/bash: line 1: make: command not found`. The equivalent focused Django
command passed. Docker was not installed and was not invoked.

Bounded local Playwright evidence passed for: the approved hero image and local
font loading, no Google Fonts request, Motion 13.4 detection, no fallback asset,
concern click and keyboard selection, scalp/hair-fall route finding, treatment
rail counter movement, booking and WhatsApp destinations, one mobile quick-action
bar, and reduced motion. The final report is
`audit-artifacts/hero-final-functionality.json`.

Initial homepage Axe runs under reduced motion had zero blocking violations on
desktop and mobile, with 45 passes each. Axe still reports incomplete existing
checks for the treatment-rail `aria-label` on a plain div and contrast analysis on
partially obscured/offscreen elements. After advancing the treatment rail, one
existing contrast violation is exposed on `button[data-v37-rail-next]`; this is
outside the hero and was not changed during this bounded pass. The initial Axe
record is `audit-artifacts/hero-final-axe.json`.

Targeted Lighthouse homepage measurements after the hero change:

- Desktop report: `.lighthouseci/lhr-1792924740927.json` — performance `0.98`,
  accessibility `1.00`, best practices `1.00`, SEO `0.69`; FCP `715 ms`, LCP
  `1002 ms`, CLS `0`, TBT `0 ms`.
- Mobile report: `.lighthouseci/lhr-1792925047935.json` — performance `0.73`,
  accessibility `1.00`, best practices `1.00`, SEO `0.69`; FCP `3326 ms`, LCP
  `5017 ms`, CLS `0`, TBT `126 ms`. Mobile LCP is now the responsive approved
  portrait; it remains above the 2.5s target because the local simulated run
  still reports approximately `1726 ms` load delay and `2488 ms` render delay.
  This is documented as an open performance blocker, not claimed fixed.

### Hero comparison evidence

Fresh matching viewport captures at 1440×1000 and 390×844:

```text
audit-artifacts/hero-final-viewport-concept-desktop.png
audit-artifacts/hero-final-viewport-cms-desktop.png
audit-artifacts/hero-final-viewport-concept-mobile.png
audit-artifacts/hero-final-viewport-cms-mobile.png
audit-artifacts/hero-final-concept-desktop.png
audit-artifacts/hero-final-cms-desktop.png
audit-artifacts/hero-final-concept-mobile.png
audit-artifacts/hero-final-cms-mobile.png
audit-artifacts/hero-final-comparison-metadata.json
```

The CMS result now tracks the concept's headline scale, image placement,
portrait aspect ratio, hero whitespace, mobile image start and CTA hierarchy while
remaining CMS-rendered and using the local approved portrait. The local source
portrait is approximately 596×900; a future replacement should be an owner-
approved portrait at least 1200px wide (ideally 1600px wide), with the same
vertical framing and a clean, high-resolution original. No generated replacement
was used.

## 26 October 2026 — hero refinement round 2

This pass stayed within the approved hero/header boundary. The concern explorer,
treatments, doctor section, locations, footer and other page families were not
modified.

### Targeted refinements completed

- Reduced the desktop opening chapter from approximately 970px to 754px at the
  1440×1000 review viewport by removing the oversized copy offset and tightening
  the hero rhythm without changing the headline or medical supporting copy.
- Restored a controlled bordeaux/wine atmosphere with a restrained linear tonal
  shift. The old center seam pseudo-element remains disabled rather than being
  masked with decoration.
- Reduced the desktop portrait slot from approximately 844px to 641px and the
  mobile portrait slot to approximately 499px while retaining the approved
  portrait and its existing responsive WebP candidates. The panel now uses a
  warm, quiet surface instead of a visually oversized white block.
- Reasserted a clear three-bar, 44px mobile menu control on the v37 homepage,
  including an accessible open/close cross state. The rule covers touch widths
  through 820px so compact tablet layouts do not inherit the broken inline-flex
  presentation.
- Hid the duplicate legacy mobile action bar only on the v37 homepage and kept
  the same CMS-backed Call, WhatsApp and Book destinations in the styled v37
  quickbar. No contact route or appointment-request behavior changed.
- Preserved the Motion 13.4 runtime, reduced-motion behavior, local fonts,
  server-rendered Wagtail structure, responsive image loading and rollback flag.

### Round 2 evidence and checks

Fresh local evidence is intentionally untracked:

```text
audit-artifacts/hero-round2-desktop.png
audit-artifacts/hero-round2-mobile.png
audit-artifacts/hero-round2-functionality.json
audit-artifacts/hero-round2-axe.json
```

The bounded Playwright check passed at 1440×1000 and 390×844 for hero geometry,
local fonts, no document overflow, wine background, hidden seam, CTA routes,
quickbar destinations, approved portrait loading and reduced motion. Mobile
touch and keyboard menu open/close behavior both passed. Axe found zero blocking
violations on both viewports; it still reports two incomplete existing analyses
(`aria-prohibited-attr` on `.v37-rail-controls` and contrast analysis on
partially obscured/offscreen treatment-rail content), which remain outside this
hero-only pass.

The latest Lighthouse collection is preserved in the local `.lighthouseci/`
directory:

- Desktop `lhr-1793004461761.json`: performance `0.98`, FCP `695 ms`, LCP
  `1003 ms`, CLS `0`, TBT `0 ms`.
- Mobile `lhr-1793004481557.json`: performance `0.75`, FCP `3325 ms`, LCP
  `4999 ms`, CLS `0`, TBT `0 ms`.

Mobile LCP remains above the 2.5s project target and is still an open
performance blocker. The visual refinement does not claim to have fixed it.

### Remaining work and approval gate

- Await explicit owner visual approval of the hero before touching the concern
  explorer, treatment library, doctor section, locations, footer or other page
  families.
- Do not claim the concept and CMS are pixel-identical: the CMS uses its approved
  local portrait and CMS header/quick-action behavior, while the reference uses
  its own static assets and `/concept/` links.
- Mobile Lighthouse remains below the project target; investigate only after hero
  visual approval, beginning with CSS critical-path/render delay and the simulated
  mobile image preload behavior.
- The existing post-interaction treatment-rail contrast issue and incomplete
  `aria-prohibited-attr` check remain outside this hero checkpoint.

## Completed in this milestone

### Karan Nagar address contrast

- Added a final-cascade rule for the dark `.v37-clinic-card` address.
- The address now uses opaque `#fffaf6` on `#681431`, a measured contrast ratio
  above 11:1 and therefore above WCAG AA for normal text.
- The rule is scoped to editorial v37 and loaded after the existing dark-mode
  correction, so `AASTHA_EDITORIAL_V37=0` remains a safe rollback.
- Added a regression contract for CSS load order, the explicit foreground and
  opacity reset, and the contrast calculation.

### Conditions directory empty state

- `ContentIndexPage` now exposes whether it has any live, public child pages
  before pagination.
- The v37 and legacy renderers distinguish an actually empty directory from a
  search that matches no cards.
- The public empty state says that condition guides are currently unavailable
  and directs a person with a skin concern to request individual assessment.
- Public editor/admin instructions were removed from this empty state.
- The v37 search empty state is shown only when published cards exist and the
  current query matches none of them.
- Added tests for flag-on/flag-off rendering, live/public filtering, and search
  empty-state gating.

## Changed files

- `home/models.py` — published-child state for directory contexts.
- `home/templates/home/editorial_v37/index.html` — v37 condition and search
  empty states plus the client-state data attribute.
- `home/templates/home/content_index_page.html` — legacy-safe public empty state.
- `home/static/js/editorial-v37-index.js` — search empty-state gating.
- `home/static/css/editorial-v37-release-gate.css` — opaque high-contrast clinic
  address rule.
- `home/test_accessibility_contrast.py` — Karan address regression contract.
- `home/test_editorial_v37.py` — Conditions directory regression coverage.
- `.nvmrc`, `frontend/package-lock.json`, `Dockerfile`, `Makefile`, and
  `.gitignore` — pinned frontend runtime, reproducible dependency installation,
  container build/run path, offline test entry point, and local-only build output
  exclusions.
- `README.md` — exact local setup, run, test, build and deployment-boundary notes.

## Established remaining QA debt

These items remain from the existing Phase 1 evidence and are not claimed fixed
by this milestone unless noted in the current checkpoint above:

- the homepage hero's non-photo fallback remains the non-photographic
  `home/static/images/professional/hero-care.svg` and still needs owner review;
- homepage desktop CLS was measured around 0.206;
- representative mobile LCP exceeded the 2.5s target;
- Lighthouse SEO was reported at 69 and needs root-cause investigation;
- concept-preview and CMS-staging composition are not yet fully synchronized;
- image loading, responsive composition, and complete release-gate evidence still
  need fresh verification on the final feature SHA.

The pre-existing `audit-artifacts/` directory is intentionally preserved and is
not part of this source change.

## Proposed Aastha 2.0 creative direction — approval checkpoint

### North star

Build an **editorial clinical atlas**: a calm, image-led way to move from what a
person is noticing to medically responsible information, then to a consultation
request. The experience should feel authored and memorable without turning care
into entertainment. The CMS remains the source of truth for pages, clinic facts,
doctor content, images, SEO and booking pathways.

### Design system

- **Display type:** the existing Cormorant Garamond face for expressive, short
  headlines and section pivots. Use restrained line lengths, balanced wrapping,
  and no animated text that is absent from the accessible DOM.
- **Supporting type:** the existing Manrope face for navigation, labels, body
  copy, forms and clinical notes. Keep body copy at readable sizes and measure
  line length rather than enlarging every element for effect.
- **Palette:** warm paper `#f4efe7`, soft paper `#eee6dc`, ink `#171315`, muted
  text `#655d60`, wine `#86163f`, deep wine `#5b0d2a`, and restrained gold
  `#b99766`. Dark sections use near-black ink with warm ivory text. Every new
  pair must be checked against WCAG AA; gold is for labels/rules, not long body
  copy.
- **Layout:** a 12-column desktop composition with a generous outer shell,
  editorial offsets, 1px rules and deliberate empty space. At mobile, collapse
  to one column, preserve the order of clinical information, and use horizontal
  rails only where touch and keyboard controls remain obvious.
- **Surfaces:** no gradients, glass cards or decorative card farms. Prefer paper
  fields, dark evidence panels, asymmetrical image crops and quiet borders.

### Photography and content art direction

Use approved Dr. Cheena Langer and clinic photographs when the page makes a
factual claim about the doctor or a branch. Use original or properly licensed
editorial imagery for atmosphere: skin texture, material, light, tools and
quiet portrait details. Never hotlink Pinterest, fabricate patients or clinical
outcomes, use generated doctor likenesses, or imply that decorative imagery is
medical evidence. Captions and alt text should identify meaning, not embellish a
claim.

### Page-by-page choreography

1. **Homepage — “begin with noticing”:** a composed hero pairs one clear
   clinical proposition with an approved visual and an always-visible booking
   path. The next beat is a concern explorer that changes educational routes,
   never diagnoses. Follow with a treatment rail, the care-process story, a real
   doctor feature, two location panels, and a final consultation request.
2. **Conditions and hair concerns — “the atlas”:** retain searchable directory
   routes, but make the first interaction a calm choice by concern/body area.
   Cards should expose short context and a clear guide link; empty, loading and
   no-match states must remain medically clear and never suggest a diagnosis.
3. **Treatment pages — “understand before choosing”:** use a strong editorial
   lead, a suitability/context matrix, treatment steps, clinical notes and
   related education. Use controlled reveal or tab swaps for information density,
   not a carousel that hides important content.
4. **Doctor profile — “credibility in focus”:** lead with the approved portrait,
   verified MD Dermatology, Venereology & Leprology credential and specialist
   areas already in the CMS. Follow with approach and approved media; do not add
   invented awards, affiliations, outcomes or testimonials.
5. **Locations — “make the visit easy”:** keep Karan Nagar/Amphalla and Paloura
   side by side on desktop and stacked on mobile. Address, reception hours,
   doctor slot guidance, call, directions and consultation request must be in the
   first readable view. Same-day confirmation language remains explicit.
6. **Appointment/contact — “a request, not a promise”:** reduce visual noise,
   keep the existing form and WhatsApp request contract, show the two phone
   routes, and explain that reception confirms the request. Preserve validation,
   analytics and keyboard flow.
7. **Blog and education — “read with confidence”:** use a quieter reading
   layout with topic navigation, related treatments/concerns and visible medical
   context. Avoid turning educational content into sales claims.

### Motion strategy

The smallest effective toolkit is the one already present: Motion 13.4.0 in the
existing Vite island, native CSS transitions, `IntersectionObserver`, and
progressive enhancement in the current editorial v37 JavaScript. Keep one motion
runtime. Do not add GSAP, Lenis or Three.js in the next prototype.

- Use Motion for one hero entrance sequence, one image reveal/parallax treatment,
  and meaningful content swaps in the concern/treatment explorers.
- Use CSS for focus, hover, pressed states and simple image crops.
- Use native scroll snapping/overflow for touch rails; do not hijack scrolling.
- Consider GSAP/ScrollTrigger only if a reviewed homepage storyboard proves that a
  pinned narrative cannot be maintained with the current runtime. Lenis is not
  justified until real mobile testing shows a benefit without scroll or focus
  regressions. Three.js has no current clinical or performance justification.
- `prefers-reduced-motion` must disable entrances, parallax and smooth scrolling;
  the same content and controls remain immediately visible and keyboard usable.

### Mobile, accessibility and performance constraints

- CTAs, call, WhatsApp and directions remain visible without waiting for motion.
- Every explorer has semantic controls, roving/explicit keyboard behavior,
  visible focus, live status where content changes, and a no-JavaScript reading
  path.
- Reserve image dimensions, use responsive Wagtail renditions and preload only
  the true LCP candidate. Do not trade away content or contrast for Lighthouse
  scores.
- Verify desktop and mobile representative routes with Django contracts,
  Playwright/axe where available, Lighthouse, image checks and reduced-motion
  browser checks before a homepage approval review.

## Verification record

The Conditions-focused agent ran:

```text
".venv/Scripts/python.exe" manage.py test home.test_editorial_v37.EditorialV37RolloutTests home.test_editorial_v37.ConditionsDirectoryEmptyStateTests
Ran 19 tests in 0.832s — OK

".venv/Scripts/python.exe" manage.py test home.test_editorial_v37
Ran 25 tests in 0.927s — OK

node --check home/static/js/editorial-v37-index.js — passed
git diff --check — passed
```

Fresh verification in the repository `.venv` then ran:

```text
".venv/Scripts/python.exe" manage.py test home.test_accessibility_contrast.AccessibilityContrastContractTests home.test_editorial_v37.EditorialV37RolloutTests home.test_editorial_v37.ConditionsDirectoryEmptyStateTests
Ran 23 tests in 0.323s — OK

npm --prefix frontend run build — passed (Vite 8.2.2, 2192 modules transformed)
node --check home/static/js/editorial-v37-index.js — passed
node --check home/static/js/editorial-v37-release-gate.js — passed
git diff --check — passed
```

`make test` could not be invoked on this Windows workstation because `make` is
not installed; its equivalent Django command above passed. Docker image build
was not run because Docker is not installed locally. No global tools were
installed and these are environment limitations, not application failures.

## Next milestone and approval needed

The next action is owner review of the hero comparison captures. Do not begin the
next homepage section until the owner explicitly approves this hero. The permanent
workflow is: one section → visual comparison → focused improvement → tests →
screenshots → owner approval → next section. No production, Render staging, DNS,
database or deployment action is requested.
