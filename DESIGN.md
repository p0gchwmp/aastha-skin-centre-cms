---
name: Aastha Studio Cut — Skin in Context
description: Implemented local CMS publication candidate; owner review and release QA pending.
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
rounded:
  sheet: "3px"
  action: "40px"
  circle: "50%"
spacing:
  gutter: "clamp(22px,4.4vw,80px)"
  control-gap: "24px"
  sheet-inset: "22px"
  menu-inset: "40px"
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
---

# Design System: Aastha Studio Cut — Skin in Context

## Overview

**Creative North Star: "Skin in Context: an open visual publication"**

Studio Cut gives Aastha's existing medical information the character of an authored publication: expressive upright type, real physician identity, tactile reading pathways and calm clinical prose. Deep botanical ink on warm paper anchors the system; a photographic stage, chapter colours and original open-stroke controls give it spatial character without turning medical information into spectacle.

The current local candidate spans the homepage, doctor, concern/treatment directories, treatment and journal reading, journal index, locations, consultation request, contact, about, search and utility families. Shared typography, controls and reading language connect compositions that deliberately differ by task. This record extracts implemented source, not an approved generated comp or a production style change. The owner-directed complete creative build supersedes the old homepage-only design scope for this candidate.

**Key Characteristics:**
- Upright Bricolage Grotesque display paired with Manrope reading.
- Ink, paper and petrol structure with rose, sage and apricot chapter surfaces.
- Genuine Dr. Langer photography kept distinct from illustrative skin and still-life media.
- Real links, native disclosures and scroll paths enhanced by reversible interaction.
- Family-specific compositions, with a protected and legible long-read mode.

**Authority and limits.** The normative primitives above describe `home/static/css/studio.css`; component behavior comes from `home/templates/home/studio/`, `frontend/src/studio.js` and `home/templatetags/editorial_studio.py`. Owner intent is recorded in `docs/AASTHA_2_0_CODEX_COMPLETE_CREATIVE_BUILD.md`, `docs/AASTHA_MASTER_REFERENCE_LIBRARY.md` and `docs/AASTHA_REFERENCE_ADDON_PROMPT.md`. `PRODUCT.md` still contains a historical V5 task-end sentence; use its durable clinic/accessibility constraints, not that obsolete candidate scope. No full QA pass, owner design approval, release certification, production cutover, push or deployment is implied.

**Local boundary.** `home/complete_preview.py` requires `COMPLETE_LOCAL_REVIEW`, `STUDIO_LOCAL_REVIEW`, a loopback/test host (`127.0.0.1`, `localhost`, `testserver`), `AASTHA_EDITORIAL_V37=1` (or an accepted true spelling), and selected variant `studio`; `/admin/` is excluded. Selection uses `?prototype=studio` or `COMPLETE_DEFAULT_VARIANT='studio'`. `tools/studio_review_settings.py` makes Studio the isolated local default. `?cover=context` retains the alternate arch cover; publication is the normal Studio cover. `?engine=gsap` selects the isolated comparison; it is not the default engine. Earlier Care, Richness, Signature, Flagship, V5.1, V5, V4, V3 and Living Skin remain separate preserved variants. Their old record is archived below, outside current tokens.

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

**Display Font:** self-hosted Bricolage Grotesque variable Latin TTF, with sans-serif fallback. **Body Font:** self-hosted Manrope variable WOFF2, with sans-serif fallback. Both use `font-display: swap`; the shared Studio assets preload Manrope. There is no third core family or italic display role.

The frontmatter display role is the final publication masthead; family openings override the scale intentionally. Common headings use the headline/title roles. The masthead retains the cover's width/optical variation settings (`wdth` 88, `opsz` 48). On mobile, publication title becomes `clamp(56px,16.9vw,110px)`, line-height (1.01); up to (360px), size is (16.5vw).

Clinical prose has a maximum width of (760px), the prose role above, headings with clearer reading line-heights, and paragraphs limited to (66ch) by the shared rule. At up to (700px), prose becomes (16px) with line-height (1.8). Directory rows, action labels and supporting notes use task-specific sizes; small metadata is not a substitute for essential information. Existing mobile metadata sizes are implementation facts to verify in the readability audit, not a minimum-size endorsement.

**The Reading Mode Rule.** Keep clinical body text in the dedicated prose system; do not inherit cover scale, tight display leading or scroll transforms into medical paragraphs.

## Layout

The centred wrapper caps at (1536px), with the gutter primitive above. Layout is CSS Grid/Flex, with repeated (24px)/(40px) gaps and deliberately larger chapter spacing. It has no invented universal spacing ladder. Main breakpoints are (1100px), (700px) and narrow adjustments at (360px); the alternate cover also has a wide rule at (1700px). Six-sheet choreography starts at (1101px).

The publication home uses a full-width masthead over a wide skin photographic study, an independent genuine physician stage and a consultation cut-in. At up to (700px), the headline stacks, paired imagery moves into a compact band, and request/discovery controls remain before the physician qualification row. The fixed quick contact row is (56px) high plus the safe-area inset. It replaces the hidden header request action on mobile.

The atlas has six image-backed choices across desktop and a three-column mobile choice grid; a separate image/context stage carries published links. Treatment sheets settle into three columns on wide screens, two at tablet, and a native horizontal snap sequence on mobile. The exhibition uses offset image-led items in a native scroll rail. Physician, care, scope, journal and branches change the homepage's rhythm rather than repeating a uniform card grid.

Family modes are distinct: the directory has an oversized collection heading, real search and grouped open rows; journal has a notebook cover and an asymmetrical issue sequence with original SVG art; doctor has a typographic identity/portrait overlap; contact exposes large direct telephone actions on sage; about uses a petrol opening and contextual doorways; locations emphasize branch planning and optional real CMS clinic photography; request puts fields before the supporting notebook aside. Search and not-found retain useful route choices. Wagtail builder and hybrid additions retain explicit rendering paths.

Long reads use a sticky contents rail beside the article on wide screens, with active location and progress; mobile moves contents into a native disclosure and closes it on enhancement. Tables scroll within the article. A page-level progress line is decorative and hidden from assistive technology.

## Elevation & Depth

Depth comes primarily from type scale, photographic crops, overlapping paper cut-ins and chapter grounds. A single soft shadow token (`0 16px 36px rgb(16 47 42 / .13)`) supports the open navigation panel and treatment sheets. It is not a global hover-card effect. The folio introduces temporary transform depth, then resolves into an ordinary readable grid; focus flattens its sheets. Focus's (3px) outline and (7px) near-white halo are interaction affordances, not decorative elevation.

## Shapes

Actions use the rounded action primitive, with a circular arrow enclosure; rail controls are circles. Sheets, fields and the menu use the small sheet radius. Most editorial images and reading boundaries are rectangular. The alternate context cover retains an arch crop; the publication cover uses a rectangular photographic stage. Care's diagram has an arch-like sage field (`48% 48% 3px 3px`). Original icons are open-stroke linework, normally (24px), with (1.5px) stroke, round caps and joins. Branch linework is a conceptual two-node directory illustration, not a geographic map.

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

The physician comes from the genuine CMS Doctor photo with no generated replacement or invented detail. Illustrative skin/comb/cotton/notebook material is separate from clinical-result galleries and is labelled by role. The new Studio photo include has (640w)/(1280w) WebP candidates, real dimensions, responsive sizes, lazy loading by default, asynchronous decoding and explicit priority for eager images. Existing assets use the retained flagship photo include. Follow `docs/AASTHA_MEDIA_RIGHTS.md`; absent approved branch/device imagery stays an acknowledged gap. The journal's question/book artwork is original inline SVG, not a fabricated clinical image.

### Motion and accessible alternatives

Default enhancement imports Motion's `animate` and `scroll`. State swaps use (260ms), (9px) travel and the shared easing `cubic-bezier(.22,1,.36,1)`. The cover image has a scroll-linked (125px) maximum translation and scale reduction; the H1 and primary action do not wait for a reveal. The ribbon is a (75s) CSS loop, paused by hover and the motion control. Buttons transition over (200ms), link arrows (250ms), exhibition imagery (550ms).

“Pause motion” persists a local preference and exposes `aria-pressed`; reduced motion suppresses the control, removes transitions/animations and folio pinning, and leaves the sheets readable. JavaScript also checks reduced motion before swaps and smooth rail steps. Care uses IntersectionObserver to update the current stage; reading uses passive, frame-batched progress updates. Native scroll remains; no Lenis or WebGL runtime is established.

The GSAP chunk is dynamically requested only with `?engine=gsap`. It contains ScrollTrigger progression, Flip spread and Draggable comparison behavior with cleanup; its existence is not evidence that it beats Motion or has release approval. No measured winner is claimed here. Pause semantics, live preference changes, keyboard transitions, no-JS paths and every long-read route still require the project's actual QA evidence.

**The Useful Fallback Rule.** A visitor must retain real navigation, readable treatment links and reception contact when enhancement or motion is unavailable.

## Do's and Don'ts

### Do:
- **Do** treat Studio Cut as the complete isolated local candidate awaiting owner review and measured release QA.
- **Do** use the current Studio tokens and family-specific composition for new candidate screens.
- **Do** keep the physician's genuine appearance and distinguish illustrative media from patients, equipment and outcomes.
- **Do** preserve published CMS routes, medical meaning, editor paths and reception-confirmed request semantics.
- **Do** preserve native links, disclosures, readable static sheets, keyboard focus and reduced-motion alternatives.
- **Do** keep earlier variant source and history available under their own selectors.

### Don't:
- **Don't** propagate Studio defaults to production, deploy or push from this design record.
- **Don't** restore Care/V5's homepage-only boundary as the Studio implementation scope.
- **Don't** invent a pistachio token, generic chip system, new font or unimplemented component convention.
- **Don't** add generated clinician photos, stock premises presented as Aastha, patient-result fiction or unapproved medical claims.
- **Don't** claim GSAP superiority, WCAG compliance, performance targets or complete route coverage without matching evidence.
- **Don't** replace the clinical reading mode with cover choreography or make scroll motion necessary to reach a guide.

<details>
<summary>Historical Care/V5 design notes — other variants only; not Studio authority</summary>

The following prior root record is retained verbatim as a historical reference. Its scope limits, approval statements, tokens and test claims belong to the previous candidates and dates. They do not override the Studio record above.

<pre>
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
  v5-white: &quot;#fdfcfe&quot;
  v5-petal: &quot;#eee8f1&quot;
  v5-wine: &quot;#722c46&quot;
  v5-ink: &quot;#372733&quot;
  v5-muted: &quot;#655461&quot;
  v5-gold: &quot;#dbc79b&quot;
  v5-line: &quot;#d5c8d3&quot;
  v5-clear: &quot;transparent&quot;
typography:
  display:
    fontFamily: &#x27;&quot;Manrope&quot;, sans-serif&#x27;
    fontSize: &quot;clamp(88px,9.45vw,136px)&quot;
    fontWeight: 500
    lineHeight: 1
    letterSpacing: &quot;-.055em&quot;
  headline:
    fontFamily: &#x27;&quot;Manrope&quot;, sans-serif&#x27;
    fontSize: &quot;clamp(42px,4.6vw,64px)&quot;
    fontWeight: 500
    lineHeight: 1.1
    letterSpacing: &quot;-.04em&quot;
  title:
    fontFamily: &#x27;&quot;Manrope&quot;, sans-serif&#x27;
    fontSize: &quot;24px&quot;
    fontWeight: 500
    lineHeight: 1.4
    letterSpacing: &quot;-.02em&quot;
  body:
    fontFamily: &#x27;&quot;Manrope&quot;, sans-serif&#x27;
    lineHeight: 1.55
  intro:
    fontFamily: &#x27;&quot;Manrope&quot;, sans-serif&#x27;
    fontSize: &quot;18px&quot;
    lineHeight: 1.6
  label:
    fontFamily: &#x27;&quot;Manrope&quot;, sans-serif&#x27;
    fontSize: &quot;14px&quot;
    fontWeight: 600
rounded:
  primary: &quot;3px&quot;
  portrait: &quot;0&quot;
spacing:
  v5-space-xs: &quot;8px&quot;
  v5-space-sm: &quot;16px&quot;
  v5-space-md: &quot;24px&quot;
  v5-space-lg: &quot;32px&quot;
  v5-space-xl: &quot;48px&quot;
  v5-space-2xl: &quot;64px&quot;
  v5-space-3xl: &quot;96px&quot;
  v5-gutter: &quot;clamp(24px, 4.45vw, 64px)&quot;
components:
  consultation-link:
    backgroundColor: &quot;{colors.v5-wine}&quot;
    textColor: &quot;{colors.v5-white}&quot;
    typography: &quot;{typography.label}&quot;
    rounded: &quot;{rounded.primary}&quot;
    padding: &quot;16px 24px&quot;
  consultation-link-mobile:
    backgroundColor: &quot;{colors.v5-wine}&quot;
    textColor: &quot;{colors.v5-white}&quot;
    rounded: &quot;{rounded.primary}&quot;
    padding: &quot;16px&quot;
  concern-link:
    backgroundColor: &quot;{colors.v5-clear}&quot;
    textColor: &quot;{colors.v5-wine}&quot;
  guide-row:
    backgroundColor: &quot;{colors.v5-clear}&quot;
    textColor: &quot;{colors.v5-ink}&quot;
    padding: &quot;16px 0&quot;
  motion-toggle:
    backgroundColor: &quot;{colors.v5-clear}&quot;
    textColor: &quot;{colors.v5-ink}&quot;
    padding: &quot;8px 0&quot;
---

# Design System: Aastha V5 local review candidate

## Overview

**LOCAL CANDIDATE — pending owner and ChatGPT approval. Applies only to `?prototype=v5`.** This records built code, not an approved durable site-wide redesign. The baseline CMS, Living Skin, V3 and V4 remain unchanged and authoritative for their respective variants. The first cover, transition and opening concern chooser are the creative boundary; the short contact close is supporting review navigation, not a complete homepage renovation.

**Creative North Star: &quot;An open conversation with a real dermatologist&quot;**

The candidate gives the real physician and clear, generous sans-serif language room to establish trust. A native-scroll care line resolves into an open field of concerns, then a deliberate selection offers published guide routes. These are information choices rather than diagnosis or treatment recommendations. The composition uses clean white, cool petal and wine, with muted gold confined to text selection in the current build.

This is a source extraction from `home/static/css/editorial-v37-v5.css`, `home/templates/home/editorial_v37/prototype_v5.html` and `home/static/js/editorial-v37-v5.js`, reconciled with `PRODUCT.md`, `docs/AASTHA_V5_DIRECTION.md` and `docs/AASTHA_IMAGE_LICENSE_MANIFEST.md`. The supplied finish-review verdict permits a local review package only: four findings resolved; originality remains partial and approval pending. That verdict is not a release certification.

**Key Characteristics:**
- A modest, recognizable physician portrait beside expressive upright type.
- Spacious asymmetry on desktop; deliberately recomposed mobile cover.
- Published-page links enhanced into a reversible two-step chooser.
- Native scroll, visible focus, motion pause and a complete static alternative.

The YAML frontmatter owns token primitives. `.impeccable/design.json` supplies motion, breakpoints, narrative and self-contained component specimens. Its eight-step OKLCH ramps are generated panel illustrations, not additional approved CSS colours; transparent has no meaningful tonal ramp. No existing root design record was present. Format guidance comes from `.agent/skills/impeccable/reference/document.md` and `reference/degraded/documenter.md`; no executable schema or non-degraded shipped documenter definition was found in that skill tree. Validation can confirm syntax and the supplied reference&#x27;s structure, not compatibility with an absent linter. This pass used an independent documenter agent; the reference&#x27;s inline-role substitution was unnecessary.

## Colors

The palette combines a wine primary accent with cool pale surfaces and restrained tonal separation. Frontmatter names preserve the literal CSS custom-property names without the leading `--`.

### Primary
- **Aastha wine** (`v5-wine`): display type, concern links, consultation fills, contact emphasis and keyboard focus.

### Secondary
- **Cool petal** (`v5-petal`): the concern section&#x27;s continuous field and touch highlight.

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

- **Display:** the frontmatter&#x27;s desktop clamp is the cover headline. At widths up to (900px) it becomes (82px); up to (600px), `clamp(68px,20.4vw,90px)` with line-height (1.02).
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

## Elevation &amp; Depth

No box-shadow vocabulary is implemented. Depth comes from the cool discovery surface, type scale, open spacing and thin route separators. The mobile menu overlays content at z-index (100); the fixed mobile contact bar sits at (400), and the skip link at (1100). These are functional stacking values, not permission to introduce floating decorative cards.

## Shapes

The consultation action has the small corner radius recorded in the frontmatter. The physician image is rectangular, with no filter, blend treatment or rotation. Concern choices are unboxed words, and published guides are open rows with a single bottom border. Neither a generic card component nor a text-input style is built in this candidate; neither is synthesized here.

## Components

### Consultation links

Wine-filled links use the inverse text and radius primitives, inline arrow SVG, a (32px) gap and a minimum height of (54px). Mobile uses a (24px) gap, (13px) text and (48px) minimum height. There is no implemented hover transform or recolour. Active state thickens text decoration; keyboard focus uses a (3px) wine outline offset by (5px). The action navigates to the existing consultation-request route; reception confirms requests.

### Navigation and quick contact

The desktop navigation is an open text row. At up to (900px), a native `details`/`summary` menu replaces it with a bordered white panel. At up to (600px), the header booking link is hidden and a three-column fixed call / WhatsApp / request bar appears, with safe-area bottom padding. Existing routes and CMS contact settings supply destinations. The review comparison disclosure links to unchanged variants and stays outside the opening viewport.

### Approved physician image

The `v5_physician` context tag selects only the active doctor with slug `dr-cheena-langer`. The template uses that doctor&#x27;s Wagtail Image, with no generic homepage-image fallback. The isolated review fixture assigns the approved physician photograph. WebP renditions use `max-300x460` and `max-596x900`, real dimensions, `srcset`, high fetch priority and asynchronous decoding. An absent source renders no image. The `sizes` attribute matches the CSS portrait widths: (180px), (240px), (260px) and (296px).

### Concern chooser and published guide rows

Each concern starts as a real link to its first published page. JavaScript enhances ordinary activation into a second step, hides other concerns and reveals that concern&#x27;s reading choices. It preserves modified-click navigation. An `aria-expanded` state, controlled region and live status explain the change. Focus moves to “All concerns”; returning restores focus to the previous concern. Without JavaScript, the links still open published guides. The interface does not collect symptoms or provide a diagnosis.

Guide rows use ink text, (16px) type, line separators and small inline SVG arrows; mobile type is (14px). Fine-pointer hover underlines navigation and reading routes. Focus remains the explicit global outline.

### Motion controls and transitions

The stylesheet&#x27;s literal easing token is `cubic-bezier(.23, 1, .32, 1)`. The selection animation uses the equivalent serialized `cubic-bezier(.23,1,.32,1)` for (240ms), and only for pointer activation without reduced motion. Keyboard selection is immediate. Scroll resolution uses the distinct cubic-out formula `1 - Math.pow(1 - progress, 3)`, sampled through requestAnimationFrame only while the section intersects. There is no perpetual animation loop.

The native button exposes “Pause motion” / “Resume motion” and `aria-pressed` only on motion-capable desktop. Reduced motion removes transforms, transitions and sticky choreography. The build imports no new animation library: its mechanisms are CSS, native scroll, IntersectionObserver, requestAnimationFrame and Web Animations. Motion 13.4 remains loaded by the shared shell; V5 does not add or call a motion runtime.

## Do&#x27;s and Don&#x27;ts

### Do:
- **Do** treat V5 as a local review candidate pending owner and ChatGPT approval.
- **Do** keep original CMS, Living Skin, V3 and V4 independent and available.
- **Do** use the approved physician Wagtail Image and preserve its appearance and identity.
- **Do** keep concern links useful without JavaScript and retain keyboard focus, pause and reduced-motion behavior.
- **Do** keep consultation language as a request that reception confirms.

### Don&#x27;t:
- **Don&#x27;t** promote this candidate into a site-wide design authority or change production defaults.
- **Don&#x27;t** add generated physician photography, stock patient surrogates or invented medical claims.
- **Don&#x27;t** extend the experiment beyond the cover, transition and concern chooser before approval.
- **Don&#x27;t** infer missing input, card or new-library conventions from this limited build.
- **Don&#x27;t** mistake the supplied local-review verdict for approval of originality or release readiness.

</pre>
</details>
