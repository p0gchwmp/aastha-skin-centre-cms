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
  v5-white: "#fdfcfe"
  v5-petal: "#eee8f1"
  v5-wine: "#722c46"
  v5-ink: "#372733"
  v5-muted: "#655461"
  v5-gold: "#dbc79b"
  v5-line: "#d5c8d3"
  v5-clear: "transparent"
typography:
  display:
    fontFamily: '"Manrope", sans-serif'
    fontSize: "clamp(88px,9.45vw,136px)"
    fontWeight: 500
    lineHeight: 1
    letterSpacing: "-.055em"
  headline:
    fontFamily: '"Manrope", sans-serif'
    fontSize: "clamp(42px,4.6vw,64px)"
    fontWeight: 500
    lineHeight: 1.1
    letterSpacing: "-.04em"
  title:
    fontFamily: '"Manrope", sans-serif'
    fontSize: "24px"
    fontWeight: 500
    lineHeight: 1.4
    letterSpacing: "-.02em"
  body:
    fontFamily: '"Manrope", sans-serif'
    lineHeight: 1.55
  intro:
    fontFamily: '"Manrope", sans-serif'
    fontSize: "18px"
    lineHeight: 1.6
  label:
    fontFamily: '"Manrope", sans-serif'
    fontSize: "14px"
    fontWeight: 600
rounded:
  primary: "3px"
  portrait: "0"
spacing:
  v5-space-xs: "8px"
  v5-space-sm: "16px"
  v5-space-md: "24px"
  v5-space-lg: "32px"
  v5-space-xl: "48px"
  v5-space-2xl: "64px"
  v5-space-3xl: "96px"
  v5-gutter: "clamp(24px, 4.45vw, 64px)"
components:
  consultation-link:
    backgroundColor: "{colors.v5-wine}"
    textColor: "{colors.v5-white}"
    typography: "{typography.label}"
    rounded: "{rounded.primary}"
    padding: "16px 24px"
  consultation-link-mobile:
    backgroundColor: "{colors.v5-wine}"
    textColor: "{colors.v5-white}"
    rounded: "{rounded.primary}"
    padding: "16px"
  concern-link:
    backgroundColor: "{colors.v5-clear}"
    textColor: "{colors.v5-wine}"
  guide-row:
    backgroundColor: "{colors.v5-clear}"
    textColor: "{colors.v5-ink}"
    padding: "16px 0"
  motion-toggle:
    backgroundColor: "{colors.v5-clear}"
    textColor: "{colors.v5-ink}"
    padding: "8px 0"
---

# Design System: Aastha V5 local review candidate

## Overview

**LOCAL CANDIDATE — pending owner and ChatGPT approval. Applies only to `?prototype=v5`.** This records built code, not an approved durable site-wide redesign. The baseline CMS, Living Skin, V3 and V4 remain unchanged and authoritative for their respective variants. The first cover, transition and opening concern chooser are the creative boundary; the short contact close is supporting review navigation, not a complete homepage renovation.

**Creative North Star: "An open conversation with a real dermatologist"**

The candidate gives the real physician and clear, generous sans-serif language room to establish trust. A native-scroll care line resolves into an open field of concerns, then a deliberate selection offers published guide routes. These are information choices rather than diagnosis or treatment recommendations. The composition uses clean white, cool petal and wine, with muted gold confined to text selection in the current build.

This is a source extraction from `home/static/css/editorial-v37-v5.css`, `home/templates/home/editorial_v37/prototype_v5.html` and `home/static/js/editorial-v37-v5.js`, reconciled with `PRODUCT.md`, `docs/AASTHA_V5_DIRECTION.md` and `docs/AASTHA_IMAGE_LICENSE_MANIFEST.md`. The supplied finish-review verdict permits a local review package only: four findings resolved; originality remains partial and approval pending. That verdict is not a release certification.

**Key Characteristics:**
- A modest, recognizable physician portrait beside expressive upright type.
- Spacious asymmetry on desktop; deliberately recomposed mobile cover.
- Published-page links enhanced into a reversible two-step chooser.
- Native scroll, visible focus, motion pause and a complete static alternative.

The YAML frontmatter owns token primitives. `.impeccable/design.json` supplies motion, breakpoints, narrative and self-contained component specimens. Its eight-step OKLCH ramps are generated panel illustrations, not additional approved CSS colours; transparent has no meaningful tonal ramp. No existing root design record was present. Format guidance comes from `.agent/skills/impeccable/reference/document.md` and `reference/degraded/documenter.md`; no executable schema or non-degraded shipped documenter definition was found in that skill tree. Validation can confirm syntax and the supplied reference's structure, not compatibility with an absent linter. This pass used an independent documenter agent; the reference's inline-role substitution was unnecessary.

## Colors

The palette combines a wine primary accent with cool pale surfaces and restrained tonal separation. Frontmatter names preserve the literal CSS custom-property names without the leading `--`.

### Primary
- **Aastha wine** (`v5-wine`): display type, concern links, consultation fills, contact emphasis and keyboard focus.

### Secondary
- **Cool petal** (`v5-petal`): the concern section's continuous field and touch highlight.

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

- **Display:** the frontmatter's desktop clamp is the cover headline. At widths up to (900px) it becomes (82px); up to (600px), `clamp(68px,20.4vw,90px)` with line-height (1.02).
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

## Elevation & Depth

No box-shadow vocabulary is implemented. Depth comes from the cool discovery surface, type scale, open spacing and thin route separators. The mobile menu overlays content at z-index (100); the fixed mobile contact bar sits at (400), and the skip link at (1100). These are functional stacking values, not permission to introduce floating decorative cards.

## Shapes

The consultation action has the small corner radius recorded in the frontmatter. The physician image is rectangular, with no filter, blend treatment or rotation. Concern choices are unboxed words, and published guides are open rows with a single bottom border. Neither a generic card component nor a text-input style is built in this candidate; neither is synthesized here.

## Components

### Consultation links

Wine-filled links use the inverse text and radius primitives, inline arrow SVG, a (32px) gap and a minimum height of (54px). Mobile uses a (24px) gap, (13px) text and (48px) minimum height. There is no implemented hover transform or recolour. Active state thickens text decoration; keyboard focus uses a (3px) wine outline offset by (5px). The action navigates to the existing consultation-request route; reception confirms requests.

### Navigation and quick contact

The desktop navigation is an open text row. At up to (900px), a native `details`/`summary` menu replaces it with a bordered white panel. At up to (600px), the header booking link is hidden and a three-column fixed call / WhatsApp / request bar appears, with safe-area bottom padding. Existing routes and CMS contact settings supply destinations. The review comparison disclosure links to unchanged variants and stays outside the opening viewport.

### Approved physician image

The `v5_physician` context tag selects only the active doctor with slug `dr-cheena-langer`. The template uses that doctor's Wagtail Image, with no generic homepage-image fallback. The isolated review fixture assigns the approved physician photograph. WebP renditions use `max-300x460` and `max-596x900`, real dimensions, `srcset`, high fetch priority and asynchronous decoding. An absent source renders no image. The `sizes` attribute matches the CSS portrait widths: (180px), (240px), (260px) and (296px).

### Concern chooser and published guide rows

Each concern starts as a real link to its first published page. JavaScript enhances ordinary activation into a second step, hides other concerns and reveals that concern's reading choices. It preserves modified-click navigation. An `aria-expanded` state, controlled region and live status explain the change. Focus moves to “All concerns”; returning restores focus to the previous concern. Without JavaScript, the links still open published guides. The interface does not collect symptoms or provide a diagnosis.

Guide rows use ink text, (16px) type, line separators and small inline SVG arrows; mobile type is (14px). Fine-pointer hover underlines navigation and reading routes. Focus remains the explicit global outline.

### Motion controls and transitions

The stylesheet's literal easing token is `cubic-bezier(.23, 1, .32, 1)`. The selection animation uses the equivalent serialized `cubic-bezier(.23,1,.32,1)` for (240ms), and only for pointer activation without reduced motion. Keyboard selection is immediate. Scroll resolution uses the distinct cubic-out formula `1 - Math.pow(1 - progress, 3)`, sampled through requestAnimationFrame only while the section intersects. There is no perpetual animation loop.

The native button exposes “Pause motion” / “Resume motion” and `aria-pressed` only on motion-capable desktop. Reduced motion removes transforms, transitions and sticky choreography. The build imports no new animation library: its mechanisms are CSS, native scroll, IntersectionObserver, requestAnimationFrame and Web Animations. Motion 13.4 remains loaded by the shared shell; V5 does not add or call a motion runtime.

## Do's and Don'ts

### Do:
- **Do** treat V5 as a local review candidate pending owner and ChatGPT approval.
- **Do** keep original CMS, Living Skin, V3 and V4 independent and available.
- **Do** use the approved physician Wagtail Image and preserve its appearance and identity.
- **Do** keep concern links useful without JavaScript and retain keyboard focus, pause and reduced-motion behavior.
- **Do** keep consultation language as a request that reception confirms.

### Don't:
- **Don't** promote this candidate into a site-wide design authority or change production defaults.
- **Don't** add generated physician photography, stock patient surrogates or invented medical claims.
- **Don't** extend the experiment beyond the cover, transition and concern chooser before approval.
- **Don't** infer missing input, card or new-library conventions from this limited build.
- **Don't** mistake the supplied local-review verdict for approval of originality or release readiness.
