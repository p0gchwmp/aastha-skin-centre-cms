# Aastha 2.0 — Codex Creative Takeover & Art Direction

**Project:** Aastha Skin & Dermato-Cosmetic Centre, Jammu  
**Current working copy:** `C:\Projects\aastha-skin-centre-cms`  
**Last reported Antigravity state:** `antigravity/aastha-art-direction-v4` at `462beb0` (verify locally)  
**Goal:** A distinctive, image-led, highly interactive dermatology editorial site that improves on the original Aastha concept, with trustworthy medical information and usable consultation pathways.

## 0. Do not lose the project

- The freshest work may exist **only in local Git**, not GitHub. Never replace the folder with a fresh remote clone.
- In the real workspace, run `git status --short`, `git branch --show-current`, `git log -6 --oneline`, inspect existing `AGENTS.md` and progress/restart documentation.
- First preserve uncommitted work and copy the entire repo, **including `.git`**, to a backup or create a clearly verified Git checkpoint. Preserve untracked `audit-artifacts/` and `.lighthouseci/`. Do not commit sensitive data, local DBs, or generated evidence.
- Create a dedicated local branch `codex/aastha-art-direction-v5` after safely checkpointing changes. Do not push or deploy.
- The original CMS baseline, Living Skin prototype, V3, V4 and earlier prototypes remain accessible for side-by-side comparison. Current preview normally uses port 8003, but verify its serving process and checkout. Use another port for Codex to avoid stale preview confusion.
- No changes to Render, production, staging, DNS, credentials, live databases or patient information.

## 1. Read the actual work already done

Read the current project files where present:

- `AGENTS.md`, `docs/AASTHA_2_0_PROGRESS.md`, `docs/AASTHA_2_0_NEXT_SESSION.md`, `docs/AASTHA_2_0_CREATIVE_DEVELOPMENT_BRIEF.md`.
- `docs/AASTHA_REFERENCE_ATLAS.md`, `docs/AASTHA_REFERENCE_OBSERVATIONS.md`, `docs/AASTHA_V3_REFERENCE_DECONSTRUCTION.md`, `docs/AASTHA_V3_EXPERIENCE_STORYBOARD.md`, `docs/AASTHA_V4_PHOTOGRAPHY_AND_ART_DIRECTION.md`.
- `home/templates/home/home_page.html` and `home/templates/home/editorial_v37/`; related V37 CSS/JS, motion runtime and scripts.

The latest V4 report says a light-first redesign is implemented using three type treatments (Newsreader, Cormorant, Instrument Serif), eight editorial photographs and a real approved doctor portrait. **This does not establish aesthetic approval or photographic licensing**. Reassess in the browser.

## 2. Art-direction north star

**Aastha: an interactive editorial world about skin, seen through human photography and the lens of a real dermatologist.**

Our **three primary references**:

1. **Drink NIRO** — https://www.allthingsniro.com/ — learn brand-specific character, visual protagonists, interactive storytelling and surprising but cohesive visual rhythm.
2. **All Things WTF / WTFund** — https://www.allthingswtf.com/ — learn playful discovery, expressive editorial navigation, responsive imagery and interactions with a clear purpose.
3. **Our original editorial concept** — https://aastha-editorial-concept-preview.onrender.com/ and GitHub `p0gchwmp/aastha-skin-centre`, ref `concept/editorial-interactive-v1` — this is our strongest owned reference and minimum quality floor. Study its code for marquee, drag rail, scroll progress, concern selector, route finder and narrative rhythm.

**Secondary references:** https://ffern.co/ , https://www.aesop.com/ , https://obys.agency/ , https://www.rejouice.com/ , https://thegentlewoman.co.uk/ , https://www.kinfolk.com/ , https://www.typology.com/ , https://augustinusbader.com/ . Learn isolated principles, not their exact assets or designs.

**No generic default:** cream + fashionable serif + burgundy + giant headings + border-line grids is as much an AI cliché as purple gradients. “No boxes” alone is not a design concept. Define one Aastha-specific visual idea and an original visual system to express it.

## 3. What the current design gets wrong

Repeated experiments have produced technically sound but generic-looking work:

- Overdesigned technical/scientific motifs: orbital diagrams, specimen stamps, anatomical callout pins, enormous medical jargon as decoration.
- Artificial photo treatments: repeated image plates, fixed angles, blended portraits and unrelated commercial skincare stock photos.
- Forced typography: massive serif cover headlines, excessive italics, tracked metadata and generic editorial micro-labels.
- Overly dark burgundy/black sections; then conversely a formulaic pale-paper + serif + hairline-grid look.
- Decorative motion rather than substantive interactions and too much content in framed containers.

Preserve **functional behavior** but redesign **the visual language** around authentic photography, bespoke typography, meaningful page composition and high-quality transitions.

## 4. Concrete visual design requirements

- **Photography:** Real approved Dr. Cheena Langer and clinic imagery for claims about the clinic. Natural skin, hair and detail images only when licensed, provenance-recorded and not misleading. Pinterest/other-brand images are *moodboard only*, never production assets without a licence. Stock photos must not imply real patients or results. Do not use `clinical-results/` without documented consent. The doctor portrait is approximately 596×900 and must not be artificially given new facial detail or altered skin tone. Maintain `docs/AASTHA_IMAGE_LICENSE_MANIFEST.md` with source, photographer, licence, permission and destination.
- **Typography:** Do not automatically keep or replace the font simply to look editorial. Compare V4's Newsreader / Cormorant / Instrument variants with intentional scale, weight, line breaks, spacing and real mobile screenshots. No giant serif typography as a substitute for composition. Keep medically readable body/UI type.
- **Colour:** Stop saturating the whole screen in wine, but also avoid the predictable beige-and-sage skincare template. Derive final colour relationships from real Aastha imagery and the existing wine identity; allow restrained dark scenes as contrast, if earned. Check contrast.
- **Components:** Remove decorative cards, dashed specimen labels, fake diagnostic marks and background grids that do not aid comprehension. Build spatial compositions, natural image-to-text relationships, considered editorial white space and crafted interactive states.
- **Motion:** The primary interactions are an editorial hero transition, meaningful concern-index transformation, and click-safe treatment exploration. Retain pausable marquee and navigation where beneficial. Use existing Motion 13.4, CSS and web APIs. No gratuitous WebGL/GSAP/Lenis additions. Support reduced motion, touch, keyboard, low-end mobile and no-JS reading path.
- **Language:** Doctor-led, specific, accurate, humane. Avoid meaningless poetic claims, invented statistics and a medical condition presented as diagnosed by interaction.

## 5. UI choreography, not template sections

A useful homepage journey:

1. **Opening:** Recognizable Aastha identity, a real and beautiful photographic focal point, restrained signature interaction and consultation access without waiting for animation.
2. **Bridge:** Service marquee or superior successor transitions naturally into discovery; rhythm feels authored rather than added as a widget.
3. **Skin/Hair Discovery:** A typographic + image-driven stage; switching a concern *changes the spatial composition and useful context*, not just tab content. Full keyboard/touch access and real Wagtail routes.
4. **Treatment Exhibition:** 6+ real CMS treatments presented through image, type and tactile navigation. Click-safe dragging + accessible prev/next, not a wall of duplicate cards.
5. **Care Journey:** Clarifies assessment, suitability and individualized care through meaningful visual chapters; does not hide clinical information.
6. **Doctor Feature:** Authentic portrait, verified MD credentials, specialist expertise and a calm authored profile, not invented awards.
7. **Two Clinics / Consultation:** Clearly recognizable locations, accurate phones/hours, directions and appointment request; reception confirmation is explicit.
8. **Editorial Ending:** An intentional closing composition and useful footer/navigation, not another generic CTA slab.

These are content jobs, **not mandatory repeating section templates**. Recompose their spatial order and visual rhythm where it improves the visitor experience.

## 6. Codex execution and approval gates

### Phase A — preservation and visual diagnosis

- Verify Git state and save a backup/checkpoint before editing.
- Launch actual working local CMS, not stale 8001/8003 process.
- Capture matching screenshots + motion of (a) original editorial concept, (b) Living Skin, (c) V3, (d) V4 A/B/C, and (e) target NIRO and WTF elements. Check externally sourced observations against actual browser output; note blocked URLs.
- Produce **one-page visual autopsy**: 5 biggest problems in V4, 5 assets/behaviors worth keeping, specific before/after shots. Complete a source/rights audit of 8 V4 photographs; quarantining unverified imagery from any proposed production release.

### Phase B — creative proof before total redesign

- Make one *fully working* isolated Codex V5 browser prototype of the **first two adjacent experiences** (opening cover, transition, onset of concern explorer), using the strongest authentic/cleared media.
- Use the installed design skills for critique, not theme generation. Perform an actual visual revision after viewing screenshots, not just test pass.
- Capture 1440×900, 1440×1000, 768×1024, 390×844, reduced motion and interaction video. Include before/after comparison to original concept and V4. Make sure no broken links, reflow, invisible content, unapproved imagery or console errors.
- Commit safe and verified source changes locally. Present images/video/report. **STOP for owner approval.** If not significantly better than original concept and Living Skin, do not build down-page.

### Phase C — complete homepage after approval

Apply the approved visual system to treatment exhibition, care journey, doctor, locations, appointment and footer; preserve Wagtail editability and semantic SEO/AEO. Then QA with Django tests, frontend build, Playwright, Axe, Lighthouse Core Web Vitals. The historic mobile LCP near 5 seconds is an open problem, not a pass.

## 7. No-go list

No wholesale clone or migration to React/Next/Vercel, no new hosting, no destructive resets, no remote push, no production/staging modification, no unapproved patient imagery, no unlicensed Pinterest/brand assets, no fabricated medical facts, no paid subscriptions or third-party uploads without approval, no global installer hooks without review.

**Definition of done for the first handoff:** owner can open the correct preview in Chrome and see a distinctive, photo-led, authored, actually interactive first two screens, compare them fairly against both our original concept and Living Skin, and reject them without losing existing designs.
