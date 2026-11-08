---
name: Aastha Studio V3 — Living paper atlas
description: Implemented local V3 publication system; independent creative-review verdict received, final engineering QA separate.
colors:
  st-paper: "#f7f6f0"
  st-white: "#fffefa"
  st-ink: "#183d36"
  st-muted: "#48635c"
  st-wine: "#712b44"
  st-rose: "#efced5"
  st-sage: "#dce4d7"
  st-apricot: "#f4d6bc"
  st-petrol: "#123c40"
  st-deep: "#102f2a"
  st-line: "#b7c8be"
  st-dark-line: "#57766d"
  st-clear: "transparent"
  st-error: "#9b213d"
  st-focus: "#83374f"
  st-gallery-caption: "#364c46"
  v3-copper: "#a8442a"
  v3-sand: "#e9c7a1"
  v3-leaf: "#cedcc5"
  v3-cream: "#fff9e8"
  v3-line: "#b2c2b4"
  v3-ink: "#183d36"
  v3-fold: "#e5d9bf"
typography:
  display:
    fontFamily: '"Bricolage Grotesque",sans-serif'
    fontSize: "clamp(88px,12.1vw,186px)"
    fontWeight: 550
    lineHeight: 0.84
    letterSpacing: "-.035em"
  headline:
    fontFamily: '"Bricolage Grotesque",sans-serif'
    fontSize: "clamp(40px,5.5vw,84px)"
    fontWeight: 550
    lineHeight: 1.02
    letterSpacing: "-.04em"
  title:
    fontFamily: '"Bricolage Grotesque",sans-serif'
    fontSize: "clamp(26px,2.4vw,38px)"
    fontWeight: 550
    lineHeight: 1.02
    letterSpacing: "-.04em"
  body:
    fontFamily: '"Manrope",sans-serif'
    fontSize: "16px"
    lineHeight: 1.6
  prose:
    fontFamily: '"Manrope",sans-serif'
    fontSize: "17px"
    lineHeight: 1.85
  action:
    fontFamily: '"Manrope",sans-serif'
    fontSize: "15px"
    fontWeight: 600
    lineHeight: 1.2
  doctor-heading:
    fontFamily: '"Bricolage Grotesque",sans-serif'
    fontSize: "clamp(66px,6.8vw,104px)"
    fontWeight: 400
    lineHeight: 1.02
    letterSpacing: "-.04em"
  reading-heading:
    fontFamily: '"Bricolage Grotesque",sans-serif'
    fontSize: "clamp(46px,5.1vw,78px)"
    fontWeight: 400
    lineHeight: 1.06
    letterSpacing: "-.04em"
  index-heading:
    fontFamily: '"Bricolage Grotesque",sans-serif'
    fontSize: "clamp(64px,6.3vw,100px)"
    fontWeight: 400
    lineHeight: 1.02
    letterSpacing: "-.04em"
  journal-heading:
    fontFamily: '"Bricolage Grotesque",sans-serif'
    fontSize: "clamp(76px,9vw,144px)"
    fontWeight: 400
    lineHeight: 1
    letterSpacing: "-.05em"
  visit-heading:
    fontFamily: '"Bricolage Grotesque",sans-serif'
    fontSize: "clamp(48px,5.2vw,78px)"
    fontWeight: 400
    lineHeight: 1.02
    letterSpacing: "-.04em"
rounded:
  sheet: "3px"
  action: "40px"
  circle: "50%"
spacing:
  gutter: "clamp(22px,4.4vw,80px)"
  control-gap: "24px"
  sheet-inset: "22px"
  menu-inset: "40px"
  dossier-inset: "25px 30px 20px"
  reading-jacket-inset: "28px"
components:
  button-primary:
    backgroundColor: "{colors.st-ink}"
    textColor: "{colors.st-white}"
    typography: "{typography.action}"
    rounded: "{rounded.action}"
    padding: "15px 18px 15px 25px"
  button-primary-hover:
    backgroundColor: "{colors.st-petrol}"
  button-small:
    backgroundColor: "{colors.st-ink}"
    textColor: "{colors.st-white}"
    rounded: "{rounded.action}"
    padding: "9px 12px 9px 20px"
  button-inverse:
    backgroundColor: "{colors.st-white}"
    textColor: "{colors.st-ink}"
    rounded: "{rounded.action}"
  editorial-link:
    backgroundColor: "{colors.st-clear}"
    textColor: "{colors.st-ink}"
    padding: "10px 0"
  field:
    backgroundColor: "{colors.st-white}"
    textColor: "{colors.st-ink}"
    rounded: "{rounded.sheet}"
    padding: "14px 16px"
  treatment-sheet:
    backgroundColor: "{colors.st-paper}"
    textColor: "{colors.st-ink}"
    rounded: "{rounded.sheet}"
    padding: "{spacing.sheet-inset}"
  rail-control:
    backgroundColor: "{colors.st-clear}"
    textColor: "{colors.st-ink}"
    rounded: "{rounded.circle}"
    size: "48px"
  visit-dossier:
    backgroundColor: "{colors.v3-cream}"
    textColor: "{colors.st-ink}"
    padding: "{spacing.dossier-inset}"
  visit-dossier-paloura:
    backgroundColor: "{colors.v3-leaf}"
  reading-jacket:
    backgroundColor: "{colors.v3-cream}"
    textColor: "{colors.st-ink}"
    padding: "{spacing.reading-jacket-inset}"
---

# Design System: Aastha Studio V3 — Living paper atlas

## Overview

**Creative North Star: "Skin in Context: a living paper atlas"**

Studio V3 develops Aastha's visual publication into a living paper atlas: an authentic physician portrait, original folded-paper material, practical visit dossiers and reading-led inner families. Botanical ink and warm paper retain the established identity; cream, leaf, sand and restrained copper give the original vector work a shared material vocabulary. Medical text remains ordinary, readable published information.

The implemented candidate spans home, doctor, concern/treatment directories, clinical and journal reading, journal index, locations, request, contact, about, search and utility families. V3 gives doctor credentials their own publication hierarchy, long articles an opening reading jacket, the journal a variable-width cover index and the two Jammu branches a directly useful focus/compare board. It retains V2's working atlas, six-treatment folio, exhibition and care narrative rather than counting preserved work as new V3 invention.

**Key Characteristics:**
- Upright Bricolage Grotesque display with Manrope reading.
- Original paper geometry and restrained tactile response, distinct from clinical imagery.
- Genuine Dr. Langer identity and credentials prioritized before mobile portrait imagery.
- Useful branch dossiers, optional guide helpers and reading preparation without diagnosis.
- Native document paths with static, keyboard, touch and reduced-motion alternatives.

**Scope and authority.** The owner authorized this V3 implementation and its design/motion record. The independent verdict at `C:/Projects/aastha-studio-v3-workbench/final-visual-verdict.md` says “SHIP FOR LOCAL OWNER CREATIVE REVIEW”; that is creative-review eligibility, not owner final approval or production certification. Final exact-candidate engineering, accessibility, content and performance reruns remain a separate report. This documentation pass ran no browser or product tests.

Normative tokens combine `home/static/css/studio.css` and the applied `studio-v3.css` override. Behavior is extracted from `frontend/src/studio-v3.js`, preserved `studio.js`, `v3-material.js`, `v3-visit-motion.js`, `home/templates/home/studio_v3/` and `editorial_studio_v3.py`. Intent and rights decisions are recorded in `docs/AASTHA_STUDIO_V3_CREATIVE_TECH_IMPLEMENTATION.md`, `docs/STUDIO_V3_REFERENCE_TO_IMPLEMENTATION.md` and `docs/STUDIO_V3_TOOL_ADOPTION_AND_RIGHTS.md`.

**Local boundary and history.** `studio_v3_enabled` requires `STUDIO_V3_LOCAL_REVIEW`, `STUDIO_LOCAL_REVIEW`, `COMPLETE_LOCAL_REVIEW`, the v37 environment switch, an allowed loopback/test host and a selected Studio variant; `/admin/` is excluded. `tools/studio_v3_review_settings.py` enables the isolated V3 URLconf and assets. On this worktree, `?prototype=studio-v2` restores the preserved V2 checkpoint; ordinary `studio` is V3. The local preview is `127.0.0.1:8033`, with the explicit review settings and sanitized fixture. `/creative-lab/` exists only in this local URLconf, checks the same V3 guard and returns noindex/nofollow. No production push, deployment, database rewrite or public flag change is authorized by this file.

V2's protected parent is recorded as `f92c873b7e921d269ad53dbfab5e4f232b084e3a`; retain the earlier worktree and all prior prototype selectors. The full previous design record is archived below as historical V2/Care/V5 scope, not current V3 authority. `PRODUCT.md` still contains the pre-existing “V5 task ends” sentence; its durable clinic, editor and accessibility commitments remain relevant, while that old implementation boundary is superseded.

**Evidence and limits.** This extraction visually checked matching before/after home desktop/mobile and branch desktop captures, plus V3 mobile doctor, 320px article, desktop directory and journal openings under `audit-artifacts/studio-v3-creative-tech-review/`. Source and the independent final verdict establish the other documented mechanisms. These views do not establish universal route coverage or frame pacing. Journal book/question artwork still repeats, subject-specific assets remain limited and approved real clinic/environmental/device imagery is absent. The inherited isolated CMS `ClinicLocation.doctor_hours` data differs from the owner-confirmed display slots; the read-only V3 filter presents the confirmed slots without rewriting records. Reconcile that data through the CMS before any future publication decision.

## Colors

The retained botanical ink/paper foundation gains an original paper-material palette; each role follows content, illustration or visit planning rather than arbitrary tinted sections. Frontmatter names retain the CSS token names without the leading dashes.

### Primary
- **Botanical ink** (`st-ink`): primary type, standard filled actions, navigation disclosure and footer.
- **Deep petrol** (`st-petrol`): treatment collection and about opening; the primary action hover surface.

### Secondary
- **Aastha wine** (`st-wine`): selected concern and reading states, contextual links, caret and progress accents.
- **Rose paper** (`st-rose`): physician chapter, acne sheet, text selection and original journal question artwork.
- **Soft sage** (`st-sage`): hair/aesthetic sheets, care companion, directory preview and contact surface.
- **Apricot paper** (`st-apricot`): branch planning and pigment/laser sheets.

### Tertiary
- **Paper sand** (`v3-sand`): branch scene ground and original folded artwork.
- **Paper leaf** (`v3-leaf`): Paloura dossier, care material and vector reading planes.
- **Paper cream** (`v3-cream`): selected branch, reading jacket and optional helper paper.
- **Copper pigment** (`v3-copper`): small original SVG bookmark/question and fold planes; not a new medical prose rail.
- **Paper fold** (`v3-fold`): turned dossier corner.
- **Paper line** (`v3-line`): original SVG ruling and fold shade; base interface borders continue to use `st-line` where implemented.
- **Paper ink** (`v3-ink`): source-named material/control ink; it intentionally matches botanical ink rather than inventing another hue.

### Neutral
- **Warm paper** (`st-paper`): main reading ground and caption cut-ins.
- **Near white** (`st-white`): fields, inverse text and mobile quick contact.
- **Deep botanical** (`st-deep`): selection foreground and shadow's colour basis.
- **Muted botanical** (`st-muted`): secondary explanations and practical separators.
- **Light line** (`st-line`) / **dark line** (`st-dark-line`): contextual divisions on light/dark grounds.
- **Gallery caption ink** (`st-gallery-caption`): retained clinical-gallery caption foreground, not a new result treatment.
- **Clear** (`st-clear`): native control and editorial-link backgrounds.
- **Error wine** (`st-error`): field error text and invalid border.
- **Focus wine** (`st-focus`): explicit keyboard outline with an additional near-white halo.

**The Chapter Role Rule.** Assign colour through the implemented concern, reading or visit-planning role; a new tinted panel alone does not establish a new page composition.

The sidecar's eight-step tonal ramps are synthesized panel illustrations, not additional CSS colours or tested foreground/background pairs. Transparent has no tonal ramp. The source has no separate pistachio token: the observed light green belongs to sage.

## Typography

**Display Font:** self-hosted Bricolage Grotesque variable Latin TTF, with sans-serif fallback. **Body Font:** self-hosted Manrope variable WOFF2, with sans-serif fallback. Both use `font-display: swap`; V3 assets preload both local families. There is no third core family or italic display role.

The frontmatter display role remains the inherited home publication masthead. The five additional V3 family heading roles record the actual CSS `font` shorthands; their normal weight resets to (400), while shared headings retain their existing (550) weight. Family openings override scale intentionally. Common headings use the headline/title roles. The masthead retains the cover's width/optical variation settings (`wdth` 88, `opsz` 48). On mobile, publication title becomes `clamp(56px,16.9vw,110px)`, line-height (1.01); up to (360px), size is (16.5vw).

Clinical prose has a maximum width of (760px), the prose role above, headings with clearer reading line-heights, and paragraphs limited to (66ch) by the shared rule. At up to (700px), prose becomes (16px) with line-height (1.8). Directory rows, action labels and supporting notes use task-specific sizes; small metadata is not a substitute for essential information. Existing mobile metadata sizes are implementation facts to verify in the readability audit, not a minimum-size endorsement.

V3 responsive family scales are explicit: doctor heading is (70px) through tablet, (54px) at up to (700px), (46px) at up to (360px); reading heading is (50px) through tablet, (34px)/(1.13) on mobile with tracking (-.03em), and (31px) on narrow mobile. Reading titles retain normal word breaking. Directory heading becomes (48px), then (42px); journal becomes (54px)/(1.02), then (48px). Visit index H1 becomes (43px), section H2 (39px), both (35px) on narrow mobile. Request-completion and branch-selector microcopy use the final mobile (11px) overrides; these are not permission to shrink essential information elsewhere.

**The Reading Mode Rule.** Keep clinical body text in the dedicated prose system; do not inherit cover scale, tight display leading or scroll transforms into medical paragraphs.

## Layout

The centred wrapper, inherited gutters, native scroll and shared clinical prose remain the V2 foundation. Wrapper maximum is (1536px); main breakpoints are (1100px), (700px), narrow adjustments at (360px), and the inherited wide cover rule at (1700px). Six-folio choreography starts at (1101px). The mobile quick-contact row remains fixed at (56px) plus the safe-area inset; layout must account for it.

Home keeps the broad upright masthead, then replaces the skin-macro stage with original paper artwork and a separately framed genuine portrait. The portrait has a slight static rotation, white paper border and soft shadow; material and portrait do not distort the physician's face. Mobile keeps the same two-part meaning in a compact band, with static paper by default and explicit optional light activation. The existing six-concern atlas, gathered treatment folio, native exhibition, five-stage care and service reading routes remain intact. V3 corner and material details refine those scenes without changing their medical purpose.

Doctor becomes a two-column professional publication: sticky real portrait on the left and credentials, request action, chapter compass and sourced biography on the right. Mobile puts name, degree and consultation before the portrait, makes that portrait unrotated and nonsticky, then reveals chapters and reading. Treatment/article openings are text-first reading jackets: title, approved introduction and direct actions lead; a cream companion contains original book artwork and the first published section links. On mobile the jacket art disappears while the useful opening links remain.

Directory places actual search and index choices beside a separate reading-object/helper column. Mobile hides the large artwork and desktop hover-preview panel while retaining the optional native guide and all published rows. Journal uses four columns on wide screens, with first and recurring entries spanning two columns; tablet uses three, mobile one. The alternate fan arrangement uses three/two/one columns and one DOM copy of each article. Its book/question artwork is deliberately documented as repeated, not topic-specific visual evidence.

The location index starts directly with the branch scene H1, eliminating a duplicate introduction. The sand scene pairs branch selectors with a cream or leaf dossier carrying address, two kinds of hours, same-day confirmation and Directions/Call/WhatsApp/Request actions. Compare exposes both dossiers; tablet comparison moves selectors above them; mobile stacks both and provides a quick route/action row. The abstract connector is labelled as not a map. Branch-detail pages may retain their real CMS hero when supplied.

Request retains the real form and supporting aside, adding only a small optional paper helper and required-field progress. Contact, about, search and utilities stay restrained; the shared Wagtail builder/hybrid paths remain. Long reads retain the sticky contents/progress rail on wide screens, a native mobile disclosure, (760px) prose maximum and scrollable tables. V3 adds a local published-heading selection tool, not another content source or patient record.

## Elevation & Depth

The retained base shadow supports menu and folio surfaces. V3 adds its actual paper shadow (`0 18px 36px rgb(16 47 42 / .12)`) to framed portraits, branch dossiers, reading jackets and selected image objects. Depth also comes from thin borders, deliberately turned paper corners, modest static rotation and one bounded optional material canvas. It does not come from a sitewide glass layer or generic glowing cards. The inherited (3px) focus outline with (7px) near-white halo remains an interaction affordance.

**The Bounded Material Rule.** Keep animated paper within its original decorative stage; never use a shader to obscure clinical text, warp the clinician or invent a device/patient result.

## Shapes

Retained rounded consultation actions and circular controls share the base primitives. V3's paper objects use rectangular borders, folded triangular corners and selected asymmetric lower-right image cuts: home material (90px), exhibition (50px), home journal image (45px), reduced to (45px)/(28px) for material/exhibition on mobile. The dossier corner is a (35px) clipped square. These are specific material roles, not a universal border-radius ladder.

Fourteen original (24px) glyphs use explicit (1.65px) open strokes with round joins/caps; V3 does not inherit Iconly artwork or permission. The six original vector assets are folded sheets, reading/question compositions and three nonhuman paper guides. The optional guide-fold is selected narrowly in directory/request helpers; it does not depict a doctor, receptionist, patient or anatomical model.

## Components

### Consultation actions and editorial links

V3 adds a low-opacity paper sweep on fine-pointer hover over filled actions: (220ms), skew (-16deg), removed for reduced motion. V3 editorial arrows move (3px) over (180ms). The physician chapter uses a compact “Request a visit” action on mobile; its full consultation route remains unchanged. The primary action combines the frontmatter padding with a minimum (60px) height and (24px) gap; the header small action is at least (48px). Hover shifts to petrol and rises (2px); press moves down (1px) with scale (.985). The footer uses the inverse variant. Editorial links have a current-colour bottom rule, minimum (44px) height and a small arrow translation on hover. Keyboard focus is explicit throughout. Labels describe requests; reception confirms availability.

### Navigation and disclosures

Desktop navigation stays open above (1100px). The native Explore disclosure works without JavaScript at every width; its dark panel contains actual routes. Pointer/focus previews update optional imagery and the explanatory note; mobile omits the preview image. Enhancement supplies Escape close/focus return, outside-pointer close and focus-leave close. FAQs, guide overviews, journal contents and utility contents are native disclosures. The system currently has no canonical chip/tag primitive; atlas choices are image-backed links, not chips.

### Atlas and retained links

All concern panels exist in the initial markup. Native hash links reach them without enhancement. JavaScript shows one panel, updates `aria-expanded`, and preserves ordinary modified-click behavior where implemented. Selection may use the short swap transition for pointer activation; keyboard activation is immediate. Atlas guide destinations are live public Wagtail pages, not diagnostic output. V3 branch behavior is specified separately below. Personal visit checkboxes remain page-local and do not book anything.

### Treatment sheets and exhibition

`editorial_studio.py` builds six folios from the first published treatment for each supplied concern, with CMS destinations and illustrative media. It selects the active doctor by the `dr-cheena-langer` slug. On wide screens, native scroll progression gathers and spreads the treatment sheets reversibly inside a (230svh) region with a sticky stage. “Spread the collection” locks the readable grid; focus on a sheet also flattens it. Static, mobile and reduced-motion modes retain direct reading links.

The exhibition is a scroll-snap rail with visible prev/next controls after enhancement, disabled boundary states and status text. Mouse drag uses a (7px) threshold and suppresses the resulting accidental click; native touch scrolling remains. The rail itself supports left/right keys. Hover zoom is only (1.025). Direct links and native overflow remain without JavaScript.

### Fields and consultation preparation

Request fields use the frontmatter field primitive, minimum (54px) height, a (1px) light-line border and an ink border on focus. Error wine marks invalid fields; enhancement adds associated error text and focuses the first invalid field. At up to (700px), fields use (16px) text. Request form enhancement prepares a message for review in WhatsApp; it does not claim receipt or appointment confirmation. Direct WhatsApp/call alternatives and a noscript explanation remain. Do not reproduce a faux medical form in visual specimens.

### Media and identity

The physician comes from the genuine CMS Doctor photo with no generated replacement or invented detail. Illustrative skin/comb/cotton/notebook material is separate from clinical-result galleries and is labelled by role. The new Studio photo include has (640w)/(1280w) WebP candidates, real dimensions, responsive sizes, lazy loading by default, asynchronous decoding and explicit priority for eager images. Existing assets use the retained flagship photo include. Follow `docs/AASTHA_MEDIA_RIGHTS.md`; absent approved branch/device imagery stays an acknowledged gap. V3 journal and reading artwork is original external SVG in `home/static/images/studio-v3/`; hashes and ownership are recorded in `sources.json`. It is not a fabricated clinical image. No upstream Iconly path, Bible Strong runtime/export, Liquid Logo source or licensed clinician likeness is inferred from reference access.

### Branch dossier and comparison

The server renders both complete dossiers and native hash selectors. Enhancement focuses one selected branch, publishes `aria-current=location`, updates the quick directions URL and reveals a pressed-state compare button. Modified activation preserves ordinary link behavior. The address-copy button uses the Clipboard API with a textual failure alternative. Status confirms selection, never availability. A near-view IntersectionObserver lazily imports GSAP Flip only at desktop widths (1101px+) when motion is allowed. Layout transitions use (260ms), `power2.out`; keyboard activation skips that transition. Narrow, reduced-motion, paused and no-JS paths remain useful without Flip. The filter `v3_doctor_slot` projects the owner-confirmed slots read-only; it is not a CMS data migration.

### Reading, journal and optional helpers

The optional reading checklist uses up to six published headings, labels its purpose as preparation, and keeps selections only in the current page. Copy shows success, unavailable or nothing-selected feedback; it sends no medical information automatically. Directory focus/hover updates artwork alongside the selected guide's own text. Three general artwork names are deterministically assigned to previews; that is visual consistency, not an inferred medical classification.

Journal “Fan the covers” reversibly changes the existing article DOM's layout. Pointer activation uses WAAPI (240ms) with the shared easing; keyboard and reduced/paused activation update immediately. Focus removes the fan's static item rotations. Native article links remain with JavaScript absent. The request helper is a native disclosure, and completion counts required fields whose native validity succeeds; “ready” means ready to prepare a request, not a booked appointment. Direct contact/noscript routes and the inherited controller remain authoritative.

### Motion and accessible alternatives

Default enhancement imports Motion's `animate` and `scroll`. State swaps use (260ms), (9px) travel and the shared easing `cubic-bezier(.22,1,.36,1)`. The cover image has a scroll-linked (125px) maximum translation and scale reduction; the H1 and primary action do not wait for a reveal. The ribbon is a (75s) CSS loop, paused by hover and the motion control. Buttons transition over (200ms), link arrows (250ms), exhibition imagery (550ms).

“Pause motion” persists a local preference and exposes `aria-pressed`; reduced motion suppresses the control, removes transitions/animations and folio pinning, and leaves the sheets readable. JavaScript also checks reduced motion before swaps and smooth rail steps. Care uses IntersectionObserver to update the current stage; reading uses passive, frame-batched progress updates. Native scroll remains; V3's one bounded optional WebGL stage is described below, and Lenis stays outside the core entry.

The inherited folio GSAP comparison remains query-selected by `?engine=gsap`; default folio remains Motion. V3 separately adopts the scoped lazy Flip branch-board transition described above. It does not imply a blanket GSAP win or replace native scrolling. React/R3F/ShaderGradient/Paper/Lenis/LiquidGlass trials remain in the local lab, outside the core page entry.

The original material imports OGL only on demand. The SVG paints first; desktop visibility at threshold (.15) starts a (2600ms) delay before loading when motion is allowed, while mobile requires explicit activation. “Move the light” / “Still the light” and an optional range control operate the decorative scene. There is no image sampler, HDR, remote texture or clinical image in the GLSL. Resize caps the logical scene at (900×500), DPR at (1.25) and physical drawing buffer at (360000px). The loop draws at intervals of at least (32ms), a target near (30fps), not a measured real-device guarantee.

The material controller pauses drawing when offscreen, document-hidden, explicitly stopped, globally paused or reduced-motion. Failed WebGL, the `?no-webgl` check and context loss keep the original SVG; the control reports static artwork where fallback occurs. Context loss hides the canvas. Destruction cancels frames, disconnects resize/intersection observers, removes preference/visibility/pointer handlers, removes geometry/program resources and releases the canvas/context. Pagehide teardown skips persisted back/forward-cache pages. The branch and journal controllers also destroy their active animation resources on nonpersisted pagehide. Live preference changes and all assistive paths still require the final behavioral report; these source lifecycle choices are not a test certification.

**The Useful Fallback Rule.** A visitor must retain real navigation, readable treatment links and reception contact when enhancement or motion is unavailable.

## Do's and Don'ts

### Do:
- **Do** use the implemented V3 living-paper system for the authorized local candidate, keeping V2 and all earlier checkpoints available.
- **Do** give genuine credentials, approved medical prose and useful reception/branch actions priority over material play.
- **Do** keep original paper artwork distinct from clinical evidence and retain its source/rights record.
- **Do** preserve direct links, native disclosures, static material, readable sheets, keyboard focus and reduced-motion alternatives.
- **Do** state journal asset repetition, missing approved clinic photos and the inherited CMS hours discrepancy honestly.
- **Do** bind engineering and performance claims to their actual tested source/report, separately from the creative verdict.

### Don't:
- **Don't** treat local owner-review eligibility as production approval, deploy or push from this design record.
- **Don't** infer an Iconly licence or Bible Strong embedding/export permission from research; no upstream assets are selected.
- **Don't** add shaders to medical/legal reading, distort the physician or invent patient results, clinic premises or device models.
- **Don't** count the retained V2 folio as a new V3 invention or describe all GSAP use as query-only.
- **Don't** make material activation, clipboard access, hover or motion necessary to read a guide or request reception contact.
- **Don't** claim the small general-purpose journal artwork library provides unique subject-specific covers.

<details>
<summary>Historical Studio V2 / Care / V5 design record — preserved checkpoint only</summary>

The complete prior record is retained verbatim below. Its V2 visual descriptions, old approval/test statements and earlier variant boundaries apply only to those historical candidates; current V3 authority is above.

<pre>
---
name: Aastha Studio Cut — Skin in Context
description: Implemented local CMS publication candidate; owner review and release QA pending.
colors:
  st-paper: &quot;#f7f6f0&quot;
  st-white: &quot;#fffefa&quot;
  st-ink: &quot;#183d36&quot;
  st-muted: &quot;#48635c&quot;
  st-wine: &quot;#712b44&quot;
  st-rose: &quot;#efced5&quot;
  st-sage: &quot;#dce4d7&quot;
  st-apricot: &quot;#f4d6bc&quot;
  st-petrol: &quot;#123c40&quot;
  st-deep: &quot;#102f2a&quot;
  st-line: &quot;#b7c8be&quot;
  st-dark-line: &quot;#57766d&quot;
  st-clear: &quot;transparent&quot;
  st-error: &quot;#9b213d&quot;
  st-focus: &quot;#83374f&quot;
  st-gallery-caption: &quot;#364c46&quot;
typography:
  display:
    fontFamily: &#x27;&quot;Bricolage Grotesque&quot;,sans-serif&#x27;
    fontSize: &quot;clamp(88px,12.1vw,186px)&quot;
    fontWeight: 550
    lineHeight: 0.84
    letterSpacing: &quot;-.035em&quot;
  headline:
    fontFamily: &#x27;&quot;Bricolage Grotesque&quot;,sans-serif&#x27;
    fontSize: &quot;clamp(40px,5.5vw,84px)&quot;
    fontWeight: 550
    lineHeight: 1.02
    letterSpacing: &quot;-.04em&quot;
  title:
    fontFamily: &#x27;&quot;Bricolage Grotesque&quot;,sans-serif&#x27;
    fontSize: &quot;clamp(26px,2.4vw,38px)&quot;
    fontWeight: 550
    lineHeight: 1.02
    letterSpacing: &quot;-.04em&quot;
  body:
    fontFamily: &#x27;&quot;Manrope&quot;,sans-serif&#x27;
    fontSize: &quot;16px&quot;
    lineHeight: 1.6
  prose:
    fontFamily: &#x27;&quot;Manrope&quot;,sans-serif&#x27;
    fontSize: &quot;17px&quot;
    lineHeight: 1.85
  action:
    fontFamily: &#x27;&quot;Manrope&quot;,sans-serif&#x27;
    fontSize: &quot;15px&quot;
    fontWeight: 600
    lineHeight: 1.2
rounded:
  sheet: &quot;3px&quot;
  action: &quot;40px&quot;
  circle: &quot;50%&quot;
spacing:
  gutter: &quot;clamp(22px,4.4vw,80px)&quot;
  control-gap: &quot;24px&quot;
  sheet-inset: &quot;22px&quot;
  menu-inset: &quot;40px&quot;
components:
  button-primary:
    backgroundColor: &quot;{colors.st-ink}&quot;
    textColor: &quot;{colors.st-white}&quot;
    typography: &quot;{typography.action}&quot;
    rounded: &quot;{rounded.action}&quot;
    padding: &quot;15px 18px 15px 25px&quot;
  button-primary-hover:
    backgroundColor: &quot;{colors.st-petrol}&quot;
  button-small:
    backgroundColor: &quot;{colors.st-ink}&quot;
    textColor: &quot;{colors.st-white}&quot;
    rounded: &quot;{rounded.action}&quot;
    padding: &quot;9px 12px 9px 20px&quot;
  button-inverse:
    backgroundColor: &quot;{colors.st-white}&quot;
    textColor: &quot;{colors.st-ink}&quot;
    rounded: &quot;{rounded.action}&quot;
  editorial-link:
    backgroundColor: &quot;{colors.st-clear}&quot;
    textColor: &quot;{colors.st-ink}&quot;
    padding: &quot;10px 0&quot;
  field:
    backgroundColor: &quot;{colors.st-white}&quot;
    textColor: &quot;{colors.st-ink}&quot;
    rounded: &quot;{rounded.sheet}&quot;
    padding: &quot;14px 16px&quot;
  treatment-sheet:
    backgroundColor: &quot;{colors.st-paper}&quot;
    textColor: &quot;{colors.st-ink}&quot;
    rounded: &quot;{rounded.sheet}&quot;
    padding: &quot;{spacing.sheet-inset}&quot;
  rail-control:
    backgroundColor: &quot;{colors.st-clear}&quot;
    textColor: &quot;{colors.st-ink}&quot;
    rounded: &quot;{rounded.circle}&quot;
    size: &quot;48px&quot;
---

# Design System: Aastha Studio Cut — Skin in Context

## Overview

**Creative North Star: &quot;Skin in Context: an open visual publication&quot;**

Studio Cut gives Aastha&#x27;s existing medical information the character of an authored publication: expressive upright type, real physician identity, tactile reading pathways and calm clinical prose. Deep botanical ink on warm paper anchors the system; a photographic stage, chapter colours and original open-stroke controls give it spatial character without turning medical information into spectacle.

The current local candidate spans the homepage, doctor, concern/treatment directories, treatment and journal reading, journal index, locations, consultation request, contact, about, search and utility families. Shared typography, controls and reading language connect compositions that deliberately differ by task. This record extracts implemented source, not an approved generated comp or a production style change. The owner-directed complete creative build supersedes the old homepage-only design scope for this candidate.

**Key Characteristics:**
- Upright Bricolage Grotesque display paired with Manrope reading.
- Ink, paper and petrol structure with rose, sage and apricot chapter surfaces.
- Genuine Dr. Langer photography kept distinct from illustrative skin and still-life media.
- Real links, native disclosures and scroll paths enhanced by reversible interaction.
- Family-specific compositions, with a protected and legible long-read mode.

**Authority and limits.** The normative primitives above describe `home/static/css/studio.css`; component behavior comes from `home/templates/home/studio/`, `frontend/src/studio.js` and `home/templatetags/editorial_studio.py`. Owner intent is recorded in `docs/AASTHA_2_0_CODEX_COMPLETE_CREATIVE_BUILD.md`, `docs/AASTHA_MASTER_REFERENCE_LIBRARY.md` and `docs/AASTHA_REFERENCE_ADDON_PROMPT.md`. `PRODUCT.md` still contains a historical V5 task-end sentence; use its durable clinic/accessibility constraints, not that obsolete candidate scope. No full QA pass, owner design approval, release certification, production cutover, push or deployment is implied.

**Local boundary.** `home/complete_preview.py` requires `COMPLETE_LOCAL_REVIEW`, `STUDIO_LOCAL_REVIEW`, a loopback/test host (`127.0.0.1`, `localhost`, `testserver`), `AASTHA_EDITORIAL_V37=1` (or an accepted true spelling), and selected variant `studio`; `/admin/` is excluded. Selection uses `?prototype=studio` or `COMPLETE_DEFAULT_VARIANT=&#x27;studio&#x27;`. `tools/studio_review_settings.py` makes Studio the isolated local default. `?cover=context` retains the alternate arch cover; publication is the normal Studio cover. `?engine=gsap` selects the isolated comparison; it is not the default engine. Earlier Care, Richness, Signature, Flagship, V5.1, V5, V4, V3 and Living Skin remain separate preserved variants. Their old record is archived below, outside current tokens.

**Evidence boundary.** The supplied draft screenshots checked visually were desktop/mobile home and desktop directory, journal, contact and about under `C:/Projects/aastha-studio-workbench/draft/`. They corroborate the opening compositions, not every route or state. Source inspection establishes the other family mechanisms; ongoing browser, accessibility, SEO and performance reports must establish their measured status. This documentation pass makes no new runtime test claim.

## Colors

The palette reads as botanical ink and paper, with photo-friendly chapter colours rather than an interchangeable tint system. Frontmatter names retain the CSS token names without the leading dashes.

### Primary
- **Botanical ink** (`st-ink`): primary type, standard filled actions, navigation disclosure and footer.
- **Deep petrol** (`st-petrol`): treatment collection and about opening; the primary action hover surface.

### Secondary
- **Aastha wine** (`st-wine`): selected concern and reading states, contextual links, caret and progress accents.
- **Rose paper** (`st-rose`): physician chapter, acne sheet, text selection and original journal question artwork.
- **Soft sage** (`st-sage`): hair/aesthetic sheets, care companion, directory preview and contact surface.
- **Apricot paper** (`st-apricot`): branch planning and pigment/laser sheets.

### Neutral
- **Warm paper** (`st-paper`): main reading ground and caption cut-ins.
- **Near white** (`st-white`): fields, inverse text and mobile quick contact.
- **Deep botanical** (`st-deep`): selection foreground and shadow&#x27;s colour basis.
- **Muted botanical** (`st-muted`): secondary explanations and practical separators.
- **Light line** (`st-line`) / **dark line** (`st-dark-line`): contextual divisions on light/dark grounds.
- **Gallery caption ink** (`st-gallery-caption`): retained clinical-gallery caption foreground, not a new result treatment.
- **Clear** (`st-clear`): native control and editorial-link backgrounds.
- **Error wine** (`st-error`): field error text and invalid border.
- **Focus wine** (`st-focus`): explicit keyboard outline with an additional near-white halo.

**The Chapter Role Rule.** Assign colour through the implemented concern, reading or visit-planning role; a new tinted panel alone does not establish a new page composition.

The sidecar&#x27;s eight-step tonal ramps are synthesized panel illustrations, not additional CSS colours or tested foreground/background pairs. Transparent has no tonal ramp. The source has no separate pistachio token: the observed light green belongs to sage.

## Typography

**Display Font:** self-hosted Bricolage Grotesque variable Latin TTF, with sans-serif fallback. **Body Font:** self-hosted Manrope variable WOFF2, with sans-serif fallback. Both use `font-display: swap`; the shared Studio assets preload Manrope. There is no third core family or italic display role.

The frontmatter display role is the final publication masthead; family openings override the scale intentionally. Common headings use the headline/title roles. The masthead retains the cover&#x27;s width/optical variation settings (`wdth` 88, `opsz` 48). On mobile, publication title becomes `clamp(56px,16.9vw,110px)`, line-height (1.01); up to (360px), size is (16.5vw).

Clinical prose has a maximum width of (760px), the prose role above, headings with clearer reading line-heights, and paragraphs limited to (66ch) by the shared rule. At up to (700px), prose becomes (16px) with line-height (1.8). Directory rows, action labels and supporting notes use task-specific sizes; small metadata is not a substitute for essential information. Existing mobile metadata sizes are implementation facts to verify in the readability audit, not a minimum-size endorsement.

**The Reading Mode Rule.** Keep clinical body text in the dedicated prose system; do not inherit cover scale, tight display leading or scroll transforms into medical paragraphs.

## Layout

The centred wrapper caps at (1536px), with the gutter primitive above. Layout is CSS Grid/Flex, with repeated (24px)/(40px) gaps and deliberately larger chapter spacing. It has no invented universal spacing ladder. Main breakpoints are (1100px), (700px) and narrow adjustments at (360px); the alternate cover also has a wide rule at (1700px). Six-sheet choreography starts at (1101px).

The publication home uses a full-width masthead over a wide skin photographic study, an independent genuine physician stage and a consultation cut-in. At up to (700px), the headline stacks, paired imagery moves into a compact band, and request/discovery controls remain before the physician qualification row. The fixed quick contact row is (56px) high plus the safe-area inset. It replaces the hidden header request action on mobile.

The atlas has six image-backed choices across desktop and a three-column mobile choice grid; a separate image/context stage carries published links. Treatment sheets settle into three columns on wide screens, two at tablet, and a native horizontal snap sequence on mobile. The exhibition uses offset image-led items in a native scroll rail. Physician, care, scope, journal and branches change the homepage&#x27;s rhythm rather than repeating a uniform card grid.

Family modes are distinct: the directory has an oversized collection heading, real search and grouped open rows; journal has a notebook cover and an asymmetrical issue sequence with original SVG art; doctor has a typographic identity/portrait overlap; contact exposes large direct telephone actions on sage; about uses a petrol opening and contextual doorways; locations emphasize branch planning and optional real CMS clinic photography; request puts fields before the supporting notebook aside. Search and not-found retain useful route choices. Wagtail builder and hybrid additions retain explicit rendering paths.

Long reads use a sticky contents rail beside the article on wide screens, with active location and progress; mobile moves contents into a native disclosure and closes it on enhancement. Tables scroll within the article. A page-level progress line is decorative and hidden from assistive technology.

## Elevation &amp; Depth

Depth comes primarily from type scale, photographic crops, overlapping paper cut-ins and chapter grounds. A single soft shadow token (`0 16px 36px rgb(16 47 42 / .13)`) supports the open navigation panel and treatment sheets. It is not a global hover-card effect. The folio introduces temporary transform depth, then resolves into an ordinary readable grid; focus flattens its sheets. Focus&#x27;s (3px) outline and (7px) near-white halo are interaction affordances, not decorative elevation.

## Shapes

Actions use the rounded action primitive, with a circular arrow enclosure; rail controls are circles. Sheets, fields and the menu use the small sheet radius. Most editorial images and reading boundaries are rectangular. The alternate context cover retains an arch crop; the publication cover uses a rectangular photographic stage. Care&#x27;s diagram has an arch-like sage field (`48% 48% 3px 3px`). Original icons are open-stroke linework, normally (24px), with (1.5px) stroke, round caps and joins. Branch linework is a conceptual two-node directory illustration, not a geographic map.

## Components

### Consultation actions and editorial links

The physician chapter uses a compact “Request a visit” action on mobile; its full consultation route remains unchanged. The primary action combines the frontmatter padding with a minimum (60px) height and (24px) gap; the header small action is at least (48px). Hover shifts to petrol and rises (2px); press moves down (1px) with scale (.985). The footer uses the inverse variant. Editorial links have a current-colour bottom rule, minimum (44px) height and a small arrow translation on hover. Keyboard focus is explicit throughout. Labels describe requests; reception confirms availability.

### Navigation and disclosures

Desktop navigation stays open above (1100px). The native Explore disclosure works without JavaScript at every width; its dark panel contains actual routes. Pointer/focus previews update optional imagery and the explanatory note; mobile omits the preview image. Enhancement supplies Escape close/focus return, outside-pointer close and focus-leave close. FAQs, guide overviews, journal contents and utility contents are native disclosures. The system currently has no canonical chip/tag primitive; atlas choices are image-backed links, not chips.

### Atlas and branch choices

All concern and branch panels exist in the initial markup. Native hash links reach them without enhancement. JavaScript shows one panel, updates `aria-expanded`, and preserves ordinary modified-click behavior where implemented. Selection may use the short swap transition for pointer activation; keyboard activation is immediate. Atlas guide destinations are live public Wagtail pages, not diagnostic output. Branch details retain directions and explicit same-day confirmation language. Personal visit checkboxes remain page-local and do not book anything.

### Treatment sheets and exhibition

`editorial_studio.py` builds six folios from the first published treatment for each supplied concern, with CMS destinations and illustrative media. It selects the active doctor by the `dr-cheena-langer` slug. On wide screens, native scroll progression gathers and spreads the treatment sheets reversibly inside a (230svh) region with a sticky stage. “Spread the collection” locks the readable grid; focus on a sheet also flattens it. Static, mobile and reduced-motion modes retain direct reading links.

The exhibition is a scroll-snap rail with visible prev/next controls after enhancement, disabled boundary states and status text. Mouse drag uses a (7px) threshold and suppresses the resulting accidental click; native touch scrolling remains. The rail itself supports left/right keys. Hover zoom is only (1.025). Direct links and native overflow remain without JavaScript.

### Fields and consultation preparation

Request fields use the frontmatter field primitive, minimum (54px) height, a (1px) light-line border and an ink border on focus. Error wine marks invalid fields; enhancement adds associated error text and focuses the first invalid field. At up to (700px), fields use (16px) text. Request form enhancement prepares a message for review in WhatsApp; it does not claim receipt or appointment confirmation. Direct WhatsApp/call alternatives and a noscript explanation remain. Do not reproduce a faux medical form in visual specimens.

### Media and identity

The physician comes from the genuine CMS Doctor photo with no generated replacement or invented detail. Illustrative skin/comb/cotton/notebook material is separate from clinical-result galleries and is labelled by role. The new Studio photo include has (640w)/(1280w) WebP candidates, real dimensions, responsive sizes, lazy loading by default, asynchronous decoding and explicit priority for eager images. Existing assets use the retained flagship photo include. Follow `docs/AASTHA_MEDIA_RIGHTS.md`; absent approved branch/device imagery stays an acknowledged gap. The journal&#x27;s question/book artwork is original inline SVG, not a fabricated clinical image.

### Motion and accessible alternatives

Default enhancement imports Motion&#x27;s `animate` and `scroll`. State swaps use (260ms), (9px) travel and the shared easing `cubic-bezier(.22,1,.36,1)`. The cover image has a scroll-linked (125px) maximum translation and scale reduction; the H1 and primary action do not wait for a reveal. The ribbon is a (75s) CSS loop, paused by hover and the motion control. Buttons transition over (200ms), link arrows (250ms), exhibition imagery (550ms).

“Pause motion” persists a local preference and exposes `aria-pressed`; reduced motion suppresses the control, removes transitions/animations and folio pinning, and leaves the sheets readable. JavaScript also checks reduced motion before swaps and smooth rail steps. Care uses IntersectionObserver to update the current stage; reading uses passive, frame-batched progress updates. Native scroll remains; no Lenis or WebGL runtime is established.

The GSAP chunk is dynamically requested only with `?engine=gsap`. It contains ScrollTrigger progression, Flip spread and Draggable comparison behavior with cleanup; its existence is not evidence that it beats Motion or has release approval. No measured winner is claimed here. Pause semantics, live preference changes, keyboard transitions, no-JS paths and every long-read route still require the project&#x27;s actual QA evidence.

**The Useful Fallback Rule.** A visitor must retain real navigation, readable treatment links and reception contact when enhancement or motion is unavailable.

## Do&#x27;s and Don&#x27;ts

### Do:
- **Do** treat Studio Cut as the complete isolated local candidate awaiting owner review and measured release QA.
- **Do** use the current Studio tokens and family-specific composition for new candidate screens.
- **Do** keep the physician&#x27;s genuine appearance and distinguish illustrative media from patients, equipment and outcomes.
- **Do** preserve published CMS routes, medical meaning, editor paths and reception-confirmed request semantics.
- **Do** preserve native links, disclosures, readable static sheets, keyboard focus and reduced-motion alternatives.
- **Do** keep earlier variant source and history available under their own selectors.

### Don&#x27;t:
- **Don&#x27;t** propagate Studio defaults to production, deploy or push from this design record.
- **Don&#x27;t** restore Care/V5&#x27;s homepage-only boundary as the Studio implementation scope.
- **Don&#x27;t** invent a pistachio token, generic chip system, new font or unimplemented component convention.
- **Don&#x27;t** add generated clinician photos, stock premises presented as Aastha, patient-result fiction or unapproved medical claims.
- **Don&#x27;t** claim GSAP superiority, WCAG compliance, performance targets or complete route coverage without matching evidence.
- **Don&#x27;t** replace the clinical reading mode with cover choreography or make scroll motion necessary to reach a guide.

&lt;details&gt;
&lt;summary&gt;Historical Care/V5 design notes — other variants only; not Studio authority&lt;/summary&gt;

The following prior root record is retained verbatim as a historical reference. Its scope limits, approval statements, tokens and test claims belong to the previous candidates and dates. They do not override the Studio record above.

&lt;pre&gt;
# Aastha 2.0 — The Care Edition

Owner-approved foundation as of 7 November 2026. This worktree builds the first
CMS-backed homepage candidate for creative review. Inner families continue the
reviewed richness presentation. The gallery foreground correction applies to
retained renderers as an accessibility repair.

The composition pairs large upright Manrope with a compact genuine portrait,
then separates concern discovery, four editorial sheets, deeper treatment
reading, the doctor, consultation stages, journal and practical branch selection.
Chalk #FDFCF8 is the reading ground. Wine #762844 remains the action and identity
anchor. Sage #DCE8D9 belongs to concern orientation, petrol #244A49 to arrival,
and petal #EAD3D8 to the descending sheets. Cormorant remains the existing small
brand and reading accent. The opening copy is proposed for this creative gate.

Use existing Motion and native browser APIs. The H1 and request link paint
immediately. The portrait has one finite 600ms settlement. Concern selection
shows actual CMS guides, the folio descends within a protected sheet region,
and the exhibition supports native scrolling, drag, buttons and keyboard.
Mobile restages the content at readable sizes, with guide links before imagery.
Pause, reduced motion, no-JS, ordinary routes and feature rollback are required.

Selectors and rollback are recorded in docs/AASTHA_CARE_EDITION_REVIEW.md.
The following record continues to describe the preserved V5 variant only.

---

---
name: Aastha V5 local review candidate
description: Built cover, native-scroll transition and concern chooser for ?prototype=v5 only; approval pending.
colors:
  v5-white: &amp;quot;#fdfcfe&amp;quot;
  v5-petal: &amp;quot;#eee8f1&amp;quot;
  v5-wine: &amp;quot;#722c46&amp;quot;
  v5-ink: &amp;quot;#372733&amp;quot;
  v5-muted: &amp;quot;#655461&amp;quot;
  v5-gold: &amp;quot;#dbc79b&amp;quot;
  v5-line: &amp;quot;#d5c8d3&amp;quot;
  v5-clear: &amp;quot;transparent&amp;quot;
typography:
  display:
    fontFamily: &amp;#x27;&amp;quot;Manrope&amp;quot;, sans-serif&amp;#x27;
    fontSize: &amp;quot;clamp(88px,9.45vw,136px)&amp;quot;
    fontWeight: 500
    lineHeight: 1
    letterSpacing: &amp;quot;-.055em&amp;quot;
  headline:
    fontFamily: &amp;#x27;&amp;quot;Manrope&amp;quot;, sans-serif&amp;#x27;
    fontSize: &amp;quot;clamp(42px,4.6vw,64px)&amp;quot;
    fontWeight: 500
    lineHeight: 1.1
    letterSpacing: &amp;quot;-.04em&amp;quot;
  title:
    fontFamily: &amp;#x27;&amp;quot;Manrope&amp;quot;, sans-serif&amp;#x27;
    fontSize: &amp;quot;24px&amp;quot;
    fontWeight: 500
    lineHeight: 1.4
    letterSpacing: &amp;quot;-.02em&amp;quot;
  body:
    fontFamily: &amp;#x27;&amp;quot;Manrope&amp;quot;, sans-serif&amp;#x27;
    lineHeight: 1.55
  intro:
    fontFamily: &amp;#x27;&amp;quot;Manrope&amp;quot;, sans-serif&amp;#x27;
    fontSize: &amp;quot;18px&amp;quot;
    lineHeight: 1.6
  label:
    fontFamily: &amp;#x27;&amp;quot;Manrope&amp;quot;, sans-serif&amp;#x27;
    fontSize: &amp;quot;14px&amp;quot;
    fontWeight: 600
rounded:
  primary: &amp;quot;3px&amp;quot;
  portrait: &amp;quot;0&amp;quot;
spacing:
  v5-space-xs: &amp;quot;8px&amp;quot;
  v5-space-sm: &amp;quot;16px&amp;quot;
  v5-space-md: &amp;quot;24px&amp;quot;
  v5-space-lg: &amp;quot;32px&amp;quot;
  v5-space-xl: &amp;quot;48px&amp;quot;
  v5-space-2xl: &amp;quot;64px&amp;quot;
  v5-space-3xl: &amp;quot;96px&amp;quot;
  v5-gutter: &amp;quot;clamp(24px, 4.45vw, 64px)&amp;quot;
components:
  consultation-link:
    backgroundColor: &amp;quot;{colors.v5-wine}&amp;quot;
    textColor: &amp;quot;{colors.v5-white}&amp;quot;
    typography: &amp;quot;{typography.label}&amp;quot;
    rounded: &amp;quot;{rounded.primary}&amp;quot;
    padding: &amp;quot;16px 24px&amp;quot;
  consultation-link-mobile:
    backgroundColor: &amp;quot;{colors.v5-wine}&amp;quot;
    textColor: &amp;quot;{colors.v5-white}&amp;quot;
    rounded: &amp;quot;{rounded.primary}&amp;quot;
    padding: &amp;quot;16px&amp;quot;
  concern-link:
    backgroundColor: &amp;quot;{colors.v5-clear}&amp;quot;
    textColor: &amp;quot;{colors.v5-wine}&amp;quot;
  guide-row:
    backgroundColor: &amp;quot;{colors.v5-clear}&amp;quot;
    textColor: &amp;quot;{colors.v5-ink}&amp;quot;
    padding: &amp;quot;16px 0&amp;quot;
  motion-toggle:
    backgroundColor: &amp;quot;{colors.v5-clear}&amp;quot;
    textColor: &amp;quot;{colors.v5-ink}&amp;quot;
    padding: &amp;quot;8px 0&amp;quot;
---

# Design System: Aastha V5 local review candidate

## Overview

**LOCAL CANDIDATE — pending owner and ChatGPT approval. Applies only to `?prototype=v5`.** This records built code, not an approved durable site-wide redesign. The baseline CMS, Living Skin, V3 and V4 remain unchanged and authoritative for their respective variants. The first cover, transition and opening concern chooser are the creative boundary; the short contact close is supporting review navigation, not a complete homepage renovation.

**Creative North Star: &amp;quot;An open conversation with a real dermatologist&amp;quot;**

The candidate gives the real physician and clear, generous sans-serif language room to establish trust. A native-scroll care line resolves into an open field of concerns, then a deliberate selection offers published guide routes. These are information choices rather than diagnosis or treatment recommendations. The composition uses clean white, cool petal and wine, with muted gold confined to text selection in the current build.

This is a source extraction from `home/static/css/editorial-v37-v5.css`, `home/templates/home/editorial_v37/prototype_v5.html` and `home/static/js/editorial-v37-v5.js`, reconciled with `PRODUCT.md`, `docs/AASTHA_V5_DIRECTION.md` and `docs/AASTHA_IMAGE_LICENSE_MANIFEST.md`. The supplied finish-review verdict permits a local review package only: four findings resolved; originality remains partial and approval pending. That verdict is not a release certification.

**Key Characteristics:**
- A modest, recognizable physician portrait beside expressive upright type.
- Spacious asymmetry on desktop; deliberately recomposed mobile cover.
- Published-page links enhanced into a reversible two-step chooser.
- Native scroll, visible focus, motion pause and a complete static alternative.

The YAML frontmatter owns token primitives. `.impeccable/design.json` supplies motion, breakpoints, narrative and self-contained component specimens. Its eight-step OKLCH ramps are generated panel illustrations, not additional approved CSS colours; transparent has no meaningful tonal ramp. No existing root design record was present. Format guidance comes from `.agent/skills/impeccable/reference/document.md` and `reference/degraded/documenter.md`; no executable schema or non-degraded shipped documenter definition was found in that skill tree. Validation can confirm syntax and the supplied reference&amp;#x27;s structure, not compatibility with an absent linter. This pass used an independent documenter agent; the reference&amp;#x27;s inline-role substitution was unnecessary.

## Colors

The palette combines a wine primary accent with cool pale surfaces and restrained tonal separation. Frontmatter names preserve the literal CSS custom-property names without the leading `--`.

### Primary
- **Aastha wine** (`v5-wine`): display type, concern links, consultation fills, contact emphasis and keyboard focus.

### Secondary
- **Cool petal** (`v5-petal`): the concern section&amp;#x27;s continuous field and touch highlight.

### Tertiary
- **Muted gold** (`v5-gold`): text selection only in this build; it is not an established badge or button colour.

### Neutral
- **Clean white** (`v5-white`): page, navigation panel and inverse action text.
- **Plum ink** (`v5-ink`): primary reading text.
- **Muted plum** (`v5-muted`): qualifications, supporting explanations and contact notes.
- **Petal line** (`v5-line`): reading-route separators, mobile menu boundary and contact-bar top edge.
- **Clear** (`v5-clear`): transparent native button backgrounds.

**The Scope Rule.** These tokens describe V5 only; do not propagate them to other prototype variants or production defaults.

## Typography

**Display Font / Body Font:** locally supplied Manrope, with the literal sans-serif fallback recorded in the frontmatter. The typography is upright; no alternative display family or remote font is introduced.

The display and reading roles share one family. Scale and whitespace provide expression; small text carries practical information rather than decorative classifications. The body role records the observed family and line-height only: the V5 stylesheet does not establish an independent base font size.

- **Display:** the frontmatter&amp;#x27;s desktop clamp is the cover headline. At widths up to (900px) it becomes (82px); up to (600px), `clamp(68px,20.4vw,90px)` with line-height (1.02).
- **Headline:** discovery heading uses the frontmatter role; mobile sets (42px).
- **Title:** reading question uses the frontmatter role; mobile sets (20px).
- **Intro:** cover introduction uses the frontmatter role; mobile sets (14px).
- **Concern words:** sizes vary by position, (96px), (68px), (76px), (68px), (54px), (58px) on the wide grid, rather than one reusable type scale. At up to (1100px) all become (54px); up to (900px), (42px) except the first at (68px). Mobile uses `clamp(30px,9vw,40px)`, line-height (1.2). A selected concern becomes `clamp(44px,5.5vw,78px)` on desktop and (44px) on mobile.
- **Supporting copy:** discovery explanation is (14px), line-height (1.7), maximum (35ch), reduced to (24ch) at up to (900px); mobile removes the measure limit and uses (12px). Qualification and status roles remain subordinate.

## Layout

The content wrapper is centred with a maximum width of (1440px) and the responsive gutter token. The desktop cover and concern field use twelve equal columns with the medium spacing token between columns. The cover is at least (656px) tall, with an open left title and copy region, a (296px) physician portrait and a separate concern invitation. The portrait becomes (260px) at up to (1100px), (240px) at up to (900px) and (180px) at up to (600px).

The cover at up to (900px) has a (700px) minimum height. At up to (600px), it uses two columns, four rows and a (690px) minimum height: title then introduction/action, followed by portrait beside the invitation, then the clinic location line. The title and action are not simply pushed beneath a desktop photograph. The navigation heights are (104px), (92px) and (88px) across wide, tablet and mobile states.

The static discovery inner area has a (780px) minimum height, (730px) on mobile. Desktop choreography at (1000px) and above adds a (1320px) stage with a sticky canvas. Native scrolling over (480px) resolves the care line into its grid; it does not intercept wheel or touch input. The selected concern uses a (44%) left field, with reading choices starting at (52%) of the section width and (280px) from the top. Mobile uses a vertical concern list and reading choices in normal document flow.

**The Complete Static Field Rule.** Below the JavaScript motion breakpoint, with reduced motion, after keyboard entry or explicit exploration, expose the complete concern field without requiring scroll choreography. Focus must not move a pointer target between pointerdown and pointerup.

## Elevation &amp;amp; Depth

No box-shadow vocabulary is implemented. Depth comes from the cool discovery surface, type scale, open spacing and thin route separators. The mobile menu overlays content at z-index (100); the fixed mobile contact bar sits at (400), and the skip link at (1100). These are functional stacking values, not permission to introduce floating decorative cards.

## Shapes

The consultation action has the small corner radius recorded in the frontmatter. The physician image is rectangular, with no filter, blend treatment or rotation. Concern choices are unboxed words, and published guides are open rows with a single bottom border. Neither a generic card component nor a text-input style is built in this candidate; neither is synthesized here.

## Components

### Consultation links

Wine-filled links use the inverse text and radius primitives, inline arrow SVG, a (32px) gap and a minimum height of (54px). Mobile uses a (24px) gap, (13px) text and (48px) minimum height. There is no implemented hover transform or recolour. Active state thickens text decoration; keyboard focus uses a (3px) wine outline offset by (5px). The action navigates to the existing consultation-request route; reception confirms requests.

### Navigation and quick contact

The desktop navigation is an open text row. At up to (900px), a native `details`/`summary` menu replaces it with a bordered white panel. At up to (600px), the header booking link is hidden and a three-column fixed call / WhatsApp / request bar appears, with safe-area bottom padding. Existing routes and CMS contact settings supply destinations. The review comparison disclosure links to unchanged variants and stays outside the opening viewport.

### Approved physician image

The `v5_physician` context tag selects only the active doctor with slug `dr-cheena-langer`. The template uses that doctor&amp;#x27;s Wagtail Image, with no generic homepage-image fallback. The isolated review fixture assigns the approved physician photograph. WebP renditions use `max-300x460` and `max-596x900`, real dimensions, `srcset`, high fetch priority and asynchronous decoding. An absent source renders no image. The `sizes` attribute matches the CSS portrait widths: (180px), (240px), (260px) and (296px).

### Concern chooser and published guide rows

Each concern starts as a real link to its first published page. JavaScript enhances ordinary activation into a second step, hides other concerns and reveals that concern&amp;#x27;s reading choices. It preserves modified-click navigation. An `aria-expanded` state, controlled region and live status explain the change. Focus moves to “All concerns”; returning restores focus to the previous concern. Without JavaScript, the links still open published guides. The interface does not collect symptoms or provide a diagnosis.

Guide rows use ink text, (16px) type, line separators and small inline SVG arrows; mobile type is (14px). Fine-pointer hover underlines navigation and reading routes. Focus remains the explicit global outline.

### Motion controls and transitions

The stylesheet&amp;#x27;s literal easing token is `cubic-bezier(.23, 1, .32, 1)`. The selection animation uses the equivalent serialized `cubic-bezier(.23,1,.32,1)` for (240ms), and only for pointer activation without reduced motion. Keyboard selection is immediate. Scroll resolution uses the distinct cubic-out formula `1 - Math.pow(1 - progress, 3)`, sampled through requestAnimationFrame only while the section intersects. There is no perpetual animation loop.

The native button exposes “Pause motion” / “Resume motion” and `aria-pressed` only on motion-capable desktop. Reduced motion removes transforms, transitions and sticky choreography. The build imports no new animation library: its mechanisms are CSS, native scroll, IntersectionObserver, requestAnimationFrame and Web Animations. Motion 13.4 remains loaded by the shared shell; V5 does not add or call a motion runtime.

## Do&amp;#x27;s and Don&amp;#x27;ts

### Do:
- **Do** treat V5 as a local review candidate pending owner and ChatGPT approval.
- **Do** keep original CMS, Living Skin, V3 and V4 independent and available.
- **Do** use the approved physician Wagtail Image and preserve its appearance and identity.
- **Do** keep concern links useful without JavaScript and retain keyboard focus, pause and reduced-motion behavior.
- **Do** keep consultation language as a request that reception confirms.

### Don&amp;#x27;t:
- **Don&amp;#x27;t** promote this candidate into a site-wide design authority or change production defaults.
- **Don&amp;#x27;t** add generated physician photography, stock patient surrogates or invented medical claims.
- **Don&amp;#x27;t** extend the experiment beyond the cover, transition and concern chooser before approval.
- **Don&amp;#x27;t** infer missing input, card or new-library conventions from this limited build.
- **Don&amp;#x27;t** mistake the supplied local-review verdict for approval of originality or release readiness.

&lt;/pre&gt;
&lt;/details&gt;

</pre>
</details>
