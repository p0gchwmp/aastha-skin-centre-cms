# AASTHA 2.0 — STUDIO CUT V3
## Full creative-technology adoption and sitewide implementation contract
**Prepared:** 8 November 2026  
**For:** Existing Aastha Django/Wagtail Codex implementation project  
**Previous checked evidence:** `aastha-studio-cut-v2-review.zip` (source `f92c873b7e921d269ad53dbfab5e4f232b084e3a`, branch `codex/aastha-studio-cut-v2`).  
**Status:** New work must be isolated, local-only. No push, deployment, production promotion, database changes or DNS changes.

## OWNER'S ACTUAL GOAL
The Studio Cut V2 is a good functional, technical and art-direction foundation, but is still underproduced visually. We want an original, richly composed **digital art experience that remains a trustworthy dermatology website**. It should be exciting to scroll, beautifully photographed, playful where appropriate, tactile across devices, informative, and useful for patient decisions. The user has deliberately provided a broad ecosystem of skills, code repositories and design references. Do not dismiss those resources merely because the current Motion implementation already works. **Test their real potential through isolated prototypes**, adopt the best outputs into the existing CMS-backed site, and justify exclusions with evidence.

### Important distinction
Using every incompatible framework in production is not a sign of ambition. **Every provided resource must receive an explicit investigation outcome; every selected technique must have a visible working implementation and evidence.** A tool trial can be retained as a separate local design lab without burdening production pages. Avoid both extremes: thoughtlessly installing everything, and avoiding all new technology.

## 0 — RECOVER AND PRESERVE
- Verify `C:\Projects\aastha-studio-cut-v2`, Git branch, SHA, working tree, previous source worktrees, 96-route suite, and attached review package. The zip's source report says **`f92c873`**, but confirm rather than assuming.
- Preserve the original Codex repository, Care Edition, Signature/Richness, Studio Cut V2, all historical prototypes and their untracked evidence. Do not use `git clean`, hard reset, destructive checkout or rebuild from a potentially stale GitHub remote.
- Safely snapshot local uncommitted material. Create a separate local worktree/branch, e.g. `codex/aastha-studio-v3-creative-tech`. Keep Studio V2 visually unchanged as a fair benchmark.
- Read actual `AGENTS.md`, the site's existing project instructions, `docs/AASTHA_2_0_CODEX_COMPLETE_CREATIVE_BUILD.md`, `docs/AASTHA_MASTER_REFERENCE_LIBRARY.md`, and any current design/motion documents present. If named files are absent, report that and use the supplied attachments.
- Do not touch live patient data. Use the isolated sanitized fixture. Never send real WhatsApp enquiries during testing.

## 1 — BASELINE THE ACTUAL DESIGN, NOT JUST SCORES
The uploaded V2 package includes `after/home-1440.png`, `after/home-full-1440.jpg`, `after/home-atlas-1440.png`, `after/home-exhibition-1440.png`, `after/home-care-1440.png`, `after/home-branches-1440.png`, `after/doctor-1440.png`, `after/directory-1440.png`, `after/booking-1440.png`, interactive recordings, and `review-summary.json`.

Observed composition issue: the **Jammu branches section** uses a large empty peach field around a small central “Jammu” selector, with the actual branch descriptions and practical actions much lower. This is whitespace without enough information, visual hierarchy or activity to support it. The page is not broken, but the opportunity is substantial.

The V2 report documents 96 working routes, 46 automated axe states with zero reported violations, homepage mobile lab LCP about **2.33 s**, and **desktop 100/mobile 98–100** Lighthouse performance in sampled pages. These are *local lab* results, not field measurements or proof of complete accessibility. Preserve them as comparison baselines; final 404 edits have their own narrower verification.

Before visual changes, capture matching desktop 1440×900, tablet 768×1024, mobile 390×844 and 320×700 baselines of the homepage and major inner-page families. Include dynamic states and a real scroll recording, not just cover screenshots.

## 2 — REFERENCE AND TOOL ADOPTION REGISTER
Create `docs/STUDIO_V3_REFERENCE_TO_IMPLEMENTATION.md` with columns:
**Resource | observed feature | licence and framework | specific Aastha adaptation | route/component | exact file(s) | proof screenshot/video | decision: integrated / isolated demo / reference-only / blocked / rejected | reason.**

Do not claim a site was inspected if login, loading or browser access prevented it. Do not copy proprietary code, imagery or trademarks. Do not make the matrix a checkbox exercise: it must point to actual usable output.

### A. Primary creative sites
- Drink NIRO: https://www.allthingsniro.com/ — brand-world confidence, composition, cohesive motion.
- All Things WTF: https://www.allthingswtf.com/ — tactile discovery and chapters.
- Original Aastha editorial concept: https://aastha-editorial-concept-preview.onrender.com/ — existing treatment descent, service marquee and discovery rhythm.
- Bencho: https://bencho.dev/ — inspect **Page Peel, Card Fan, Card Swap, Image Accordion, Swipe Deck, Progressive Blur, Sweep Button, Form Error, Image Compare, Copy Field, Magnetic Letters, Hover Preview**; pick original, clinically useful adaptations.
- Iconly Pro: https://iconly.pro/ — refine a coherent set of icons and animated functional cues; verify permission for public commercial use *per acquired licence*. Iconly's public pages state differing plan-specific usage rights; don't infer all icons are free to ship.
- Rishi Thakor: https://therishithakor.com/home — transitions and visual storytelling.
- Chande Bootcamp: https://chandebootcamp.com/ — image collage and typography.
- Why Zero: https://why.zero.university/ — meaningful progressive scene interaction.
- Son Daven: https://sondaven.com/en/ — cinematic materiality and continuous transitions.
- Justin Jefferson: https://jjettas.com/ — physical-feeling stacked card movement.
- Agrumea Farm: https://www.agrumeafarm.it/ — tangible material/3D exploration.
- Edolus: https://edolus.com/ — connected-camera section storytelling.
- Klime Studio avatars and Notion creative sites: inspect if available, document blocks separately.
- Existing GetLayers examples, 60fps.design, footer.design, recent.design, godly.website, motionin.design, on.design, fontinlogo.com, and all links from the previous master library: each is for a specific reference role, not blanket copying.

### B. Animation, interactive UI and render technologies (evaluate ALL, integrate SELECTIVELY)
**Native and framework-compatible first**
- Motion (existing): retained for lightweight scroll/selection/drag animation.
- GSAP + ScrollTrigger/Flip/Draggable: https://github.com/greensock/GSAP — the V2 Motion vs GSAP folio benchmark found no measured GSAP advantage for that *same* animation, but this does not rule out novel use of Flip, timelines or complex sequencing. Prototype a genuinely different orchestration, not an identical effect again. Compare real UX benefit, motion quality and added network bytes.
- Lenis: https://github.com/darkroomengineering/lenis — test scroll feel in isolated demo only, including pinned elements, browser find, reduced motion, focus, history, mouse wheel and touch.
- CSS View Transitions, Web Animations API, SVG, native scroll timelines and IntersectionObserver: implement when they achieve the intended experience without a heavy runtime.
- OGL: https://github.com/oframe/ogl — candidate compact WebGL/GLSL experience in a *single* authorial scene.
- CurtainsJS: https://github.com/martinlaxenaire/curtainsjs — investigate responsive image-plane transitions (only rights-cleared imagery).
- Three.js: https://github.com/mrdoob/three.js — a single legitimate scene or object experience, not sitewide decorative 3D.
- PlayCanvas: https://github.com/playcanvas/engine — research/build an isolated alternative interactive scene only when the implementation is materially stronger; don't keep two competing 3D engines in production.
- GLSL and KTX2/Basis compressed textures: candidate original procedural graphics or lightweight 3D object assets; test GPU/CPU/memory, encoding fallbacks, render time and mobile GPU support. No invented 3D model of the clinic/equipment.
- Postprocessing, Aniso and original PDF creative repos: inspect for suitable *specific effects*, do not add a postprocessing chain by default.
- Vanta: https://github.com/tengbao/vanta — reference or isolated test, not a generic particles backdrop.

**Framework-specific: evaluate as scoped islands, not site migrations**
- React Bits: https://github.com/DavidHDev/react-bits — emulate or port useful effects when rights permit, or use a tiny justified React island.
- React Three Fiber: https://github.com/pmndrs/react-three-fiber — React rendering layer over Three; assess whether it warrants a single lazy-loaded island, while preserving Django/Wagtail server rendering.
- ShaderGradient: https://github.com/ruucm/shadergradient — its current v2 React renderer requires React + R3F + Three; evaluate only as isolated, lazily loaded scene, not default page backdrop.
- Next.js and Nuxt: **do not mount two replacement frameworks onto the Wagtail site.** Examine reference projects and their UX patterns; a separate isolated proof-of-concept is allowed only when its advantages are measurable and the final output can be integrated without replacing the existing CMS.
- Sanity: https://www.sanity.io/ and relevant Sanity repo — reference its portable structured-content/editorial UX. **Do not introduce a second CMS** unless Wagtail genuinely cannot support an approved editing requirement.
- shadcn/ui, Magic UI, TresJS and other framework-dependent repositories: inspect patterns, source, licensing and applicability; do not copy nonportable components into Django indiscriminately.
- Barba: https://github.com/barbajs/barba — try in lab if genuine page-to-page transitions need it, with special attention to form state, back/forward navigation, analytics and WCAG. Never globally intercept navigation without proof.

**NEW additions that must be prototyped or explicitly ruled out by measurements/licensing**
- ShaderGradient: https://github.com/ruucm/shadergradient (React/R3F/Three dependency chain; no broad global install).
- Liquid Logo: https://github.com/paper-design/liquid-logo — useful material/logo inspiration. The *app* uses PolyForm Shield licensing; do not copy it wholesale. Check the separately licensed Paper Shaders APIs or develop an original effect if rights allow. Do not transform the trusted clinic wordmark into an unreadable novelty.
- Liquid Glass JS: https://github.com/dashersw/liquid-glass-js — MIT, vanilla JS, WebGL2 glass/refraction. Prototype on ONE discrete UI surface (e.g., a floating contextual palette or specific navigation detail), compare against accessible CSS fallback. Avoid blanket glassmorphism.
- ShaderGradient alternative: original GLSL via OGL/CurtainsJS for a lighter visual effect; direct compare quality and cost.
- React Three Fiber: https://github.com/pmndrs/react-three-fiber — already above, evaluate alongside ShaderGradient.

### C. Site design and QA skills
- Taste Skill, Impeccable, Hallmark, frontend-design, Stageshow, GSAP Skills, review-animations, Playwright CLI/MCP, Lighthouse and Axe.
- Read installed SKILL.md instructions and check for overlapping guidance. **Do real critique and correction.** Do not claim a skill changed the appearance unless the before/after demonstrates it.

### D. Avatars: new user priority
Site: https://avatars.bible-strong.app/  
Source: https://github.com/smontlouis/bible-strong-avatar-lab

Research verifies the lab is a browser editor for procedural 2D avatars, with pose, eyes, expression, blinking, animation and SVG/PNG or JSON export; it supports framework-free ESM via `@bible-strong/avatar-web` as well as React. **The lab is AGPL-3.0-only**; inspect the renderer and export rights, obtain legal/owner approval for any public embedded runtime or asset where required. Do not assume AGPL components can be incorporated into the proprietary clinic frontend without reciprocal obligations.

Create THREE design proofs **without implying any actual patient/doctor likeness**:
1. A small friendly *editorial guide character* next to treatment-directory navigation, which gives concise, source-backed next steps and never diagnoses.
2. A reception-form *helper illustration* for optional field guidance and form errors. It does not impersonate reception, accept messages, or falsely confirm booking.
3. A lightweight context character/animated marker inside a journal explainer or FAQ, with a static SVG reduced-motion alternative.

Test whether the characters actually fit the Aastha aesthetic and medical trust. Avoid avatar clutter on every treatment line, cartoon doctors, smiling patient/result avatars or falsely human chat assistants. If legally cleared and visually effective, integrate at most a small coherent family; otherwise leave the proofs isolated and report why.

## 3 — PRIORITY DESIGN PROBLEMS (IMPLEMENT, DON'T JUST REPORT)
### Priority 1: The empty Jammu clinic spread (user screenshot)
Observed: peach background, oversized “Here, in Jammu” title partially off-screen because the screenshot was taken mid-scroll, a tiny centred Jammu marker, large vacant band, branch options and data located lower.

Keep open breathable space, but **give the central scene a purpose**:
- Replace the small isolated marker with an art-directed **two-location discovery composition**, using a stylized but honestly abstract geography only if it doesn't masquerade as an accurate map.
- Make Karan Nagar/Amphalla and Paloura interact with real address/hours/phone/directions data; use actual verified location records.
- Add contextual micro-animations (branch selector transitions, icon response, action emphasis, address reveal) inspired by Bencho/selected Iconly assets.
- If owner-approved branch imagery is absent, use original illustrations based on factual locations or a typographic branch-differentiation treatment. Do **not** invent exterior/interior photographs or routing times.
- Improve vertical information distribution: essential branch names and actions should be visible within the first desktop section viewport when feasible, with touch-friendly alternatives on mobile. Avoid filling whitespace with random dots, circles or decorative glass.
- Make location CTAs obvious: **Directions**, **Call**, **WhatsApp**, **Request consultation**. Distinguish request from confirmation.
- Record the before/after at matching scroll positions and viewports.

### Priority 2: More genuinely new visual materials
Build a rights-cleared asset library plus a carefully constructed set of **original illustrations, editorial annotations and at least one new animated material study**. Do not simply repeat the existing three skin macro photos or add unrelated stock products.

### Priority 3: More exciting but coherent motion
Keep the existing six-treatment folio and other working scenes. Add a purposeful new *material/microinteraction* layer and improve choreography between page families. At least one new effect should be demonstrably different from V2, rather than another rearranged photo frame.

### Priority 4: Bespoke buttons and rich content cues
Bencho-inspired tactile button and link treatments, consistent Iconly/own-icon family, contextual highlighted phrases and related-treatment discovery, accessible keyboard/mouse/touch and reduced motion. Don't use icon styles in five inconsistent weights.

### Priority 5: Every page family must have an editorial interaction
- Doctor: authentic professional feature with verified facts and a distinctive responsive narrative transition.
- Treatment: reading progress, active contents, media/related-condition preview, medically sourced key points.
- Directories: excellent live filtering, image previews, graceful empty states.
- Journal: visual covers and linked highlights; article reading experiences.
- Clinic: genuinely useful interactive branch discovery as described above.
- Consultation: beautiful fields, concise optional avatar guidance where cleared, validation feedback and honest booking state.
- Search, About and utility: restraint, polish and reliable navigation. Do not impose heavy shaders or animation on legal/privacy text.

## 4 — DEMOS THAT MUST EXIST BEFORE LIBRARY DECISIONS
Create an isolated, local **Creative Technology Laboratory** under `tools/creative-lab` or a separate static/demo-only URL in the same project, excluded from search engines and the production site.

### Lab A — Motion sequence
Existing Motion six-treatment folio vs GSAP Flip/ScrollTrigger *new* composition experiment. Compare filmic composition, reverse scroll, interaction, bundle delta, CPU/GPU load, keyboard and touch. A second identical engine benchmark is not useful.

### Lab B — Material / shader
One original, brand-compatible shader scene using OGL/GLSL or CurtainsJS, compared with ShaderGradient/R3F where practical. Also trial Liquid Glass JS on a *small* control. Include static fallback, reduced motion, no-WebGL fallback and GPU/mobile budget.

### Lab C — Tactile UI
Implement at least three selected Bencho-inspired behaviors in adapted local components—e.g. page peel for navigating a visual atlas, controlled card fan for a treatment exhibition, and refined field-error interaction for consultation. **Do not copy Bencho proprietary implementation without permission.** Use own code or licensed snippets and cite source inspirations.

### Lab D — Avatar treatment
Three character concepts, an interaction and static fallback. Record exact AGPL/rendering/export/legal outcome. Do not use a medical diagnosis persona or invented receptionist.

### Lab E — Design system / assets
Curated icon comparison including Iconly Pro rights check, and a singular optional Liquid Logo/Paper Shaders experiment with appropriate licensing. Source every asset.

After real demos, choose a **small compatible production subset**. A tool is counted as adopted only when the project contains a functioning feature, a documented source and test evidence. A tool is counted as evaluated when a tested demo or documented code/licensing analysis exists. Do not invent usage statistics.

## 5 — IMPLEMENT THE WEBSITE, NOT JUST A SHOWROOM
Once the lab identifies worthwhile choices, integrate them into the isolated Django/Wagtail Studio V3 candidate across **homepage and all major inner-page families**, reusing actual data and routes. Preserve native forms, SEO, schema, privacy, Wagtail editor behavior, accessibility and responsive image pipelines.

Use a progressive enhancement model:
- All text, links, clinic details and key medical information render server-side.
- Interactive widgets enhance, never gate, the actual information.
- Heavy scenes initialize only when near view and should be destroyed/paused offscreen.
- Reduced-motion users get a designed static experience rather than invisible blank panels.
- On touch and keyboard, every important action works without hover.
- GPU / WebGL failures show appropriate fallback without console errors or overflow.

No direct loading of unreviewed CDN scripts into production. Pin compatible versions, keep license files, run basic security checks, and build local assets through existing Vite steps. No paid account or subscription without user approval.

## 6 — QUANTIFIED CREATIVE ACCEPTANCE (QUALITY, NOT QUOTA GAMES)
- At least **three materially different** new scene/interaction concepts compared with Studio Cut V2, visible in actual side-by-side screenshots and recordings. One should address the Jammu branch composition; one should be a genuinely tactile navigation/control experience; one should test a material/shader or avatar-driven visual element.
- At least **five substantial sitewide components or page-family improvements** beyond the V2 implementation. Each documented with user purpose, source, and before/after.
- All major page families updated, not just homepage. No duplicate content, invented medical outcomes or unapproved clinic imagery.
- Every supplied new library/tool has an explicit evaluated/integrated/rejected/blocked outcome with realistic dependency and licence reasoning.
- All 96 published routes continue to work (or explain an independently verified discrepancy), existing URL/SEO contracts preserved, both feature-flag modes work.
- Comparable mobile lab LCP target <= 2.5 s, CLS <= 0.1; report performance separately for WebGL-capable and fallback devices. Do not claim that test-only scores guarantee real users' INP.
- WCAG AA automated checks plus manual keyboard, focus, touch, reduced motion and no-JS functionality. Forms must not send real messages during tests.
- Fix the obvious alignment and whitespace issue in the user-provided Jammu screenshot. Check 1920, 1440, 1024, 768, 390, 375 and 320 widths, including dark preference and zoom.
- Independent visual critique: does this look visibly richer and more authored than Studio V2, without simply becoming busier or more gamified? If not, revise.

## 7 — PHASES AND SAFE CHECKPOINTS
1. **Inspect** protected worktree + new refs + file rights. Save snapshot, create isolated branch. Produce adaptation register.
2. **Prove capabilities** in Lab A–E, with actual recordings and measurements. No framework migration.
3. **Creative system**: selected motifs, graphics, typography, icons, nav, button family and content cues. Write design tokens and motion specs.
4. **Sitewide implementation**: Home, doctor, treatments/concerns, directory, journal, clinics, consultation, about/utility. Verify and commit each coherent family.
5. **Full visual QA**: audit blank bands, alignment, scrolling, image quality, form correctness and meaningful interaction; do one real art-direction revision.
6. **Final engineering QA + review**: CMS test suites, Wagtail editability, 96-route sweep, performance, accessibility, SEO, asset rights, script-size budget, browser video. Package evidence.

Do not stop after homepage again. If a new library adds visible complexity without corresponding UX gain, keep it in the lab and choose the lighter solution in the site; document honestly.

## 8 — DELIVERABLE AND PROOF
Create an independent preview on a new local port with explicit worktree path. Produce `audit-artifacts/studio-v3-creative-tech-review/` and ZIP containing:
- Current Studio V2 vs V3 matching desktop/mobile screenshots.
- New Jammu branch composition before/after.
- All page-family sample screenshots.
- A short uninterrupted whole-homepage walkthrough plus focused motion clips.
- Motion/GSAP comparison, shader/material lab, Bencho-inspired UI demo, avatar concepts.
- Iconly selection/permission report; every acquired icon/file and its commercial license.
- Verified avatar export/renderer rights assessment and medical trust review.
- Reference-to-implementation matrix with exact source files, not only prose claims.
- Asset source and licence register, factual content audit, tested links, SEO audit.
- Full test counts, route checks, axe/keyboard/touch results, local Lighthouse comparison and final bundle sizes.
- Exact branch, full Git SHA, status, preview and restart procedure.
- List of what was *not* integrated and why, owner approvals still required and potential privacy/legal obligations.

Do not include real patient records, confidential files, credentials, databases, internal tokens, or screenshots exposing clinical imagery that was not authorized for sharing.

**No GitHub push, no Render deploy, no live database changes, no production switch. Stop once the complete local sitewide V3 and evidence package are delivered for owner review.**

---
## QUICK KICKOFF IF THIS FILE IS ATTACHED
> Read this document and the existing `AASTHA_2_0_CODEX_COMPLETE_CREATIVE_BUILD.md` plus master reference library. Use `codex/aastha-studio-cut-v2` at `f92c873` as a *reported* baseline and verify actual state. This time, do not dismiss or blindly install the provided new tools. Build and record the five Creative Technology Lab trials (Motion/GSAP, original shaders/3D, Bencho tactile UI, Bible Strong avatars, Iconly/liquid logo), choose suitable legal and performant results, and integrate genuine improvements throughout all Wagtail page families. Fix the large empty Jammu clinics scene from the screenshot. Preserve all earlier work and ship a new local Studio V3 candidate with demonstrable before/after visuals, recordings, source traces, full QA and a portable review ZIP. No push or deployment.
