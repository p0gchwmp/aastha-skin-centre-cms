---
name: Aastha Editorial Folio — V5.1 source candidate
description: Owner-pinned refinement of the cover, transition and concern guide at ?prototype=v5-1; approval pending.
colors:
  v5-white: "#f8f4ed"
  v5-petal: "#f8f4ed"
  v5-wine: "#722c46"
  v5-ink: "#32272b"
  v5-muted: "#62534f"
  v5-line: "#d9cbc0"
  v5-gold: "#dbc79b"
  v5-clear: "transparent"
typography:
  display:
    fontFamily: '"Cormorant Garamond", Georgia, serif'
    fontSize: "clamp(64px,6.8vw,94px)"
    fontWeight: 600
    lineHeight: 0.98
    letterSpacing: "-.025em"
  headline:
    fontFamily: '"Cormorant Garamond", Georgia, serif'
    fontSize: "48px"
    fontWeight: 600
    lineHeight: 1.1
    letterSpacing: "-.025em"
  concern:
    fontFamily: '"Cormorant Garamond", Georgia, serif'
    fontSize: "42px"
    fontWeight: 600
    lineHeight: 1.05
    letterSpacing: "-.015em"
  guide-title:
    fontFamily: '"Cormorant Garamond", Georgia, serif'
    fontSize: "27px"
    fontWeight: 600
    lineHeight: 1.1
  body:
    fontFamily: '"Manrope", sans-serif'
    lineHeight: 1.55
  intro:
    fontFamily: '"Manrope", sans-serif'
    fontSize: "16px"
    lineHeight: 1.7
  question:
    fontFamily: '"Manrope", sans-serif'
    fontSize: "14px"
    lineHeight: 1.5
    letterSpacing: "0"
  label:
    fontFamily: '"Manrope", sans-serif'
    fontSize: "13px"
    fontWeight: 600
rounded:
  primary: "2px"
  portrait: "0"
spacing:
  v5-space-xs: "8px"
  v5-space-sm: "16px"
  v5-space-md: "24px"
  v5-space-lg: "32px"
  v5-space-xl: "48px"
  v5-space-2xl: "64px"
  v5-space-3xl: "96px"
  v5-gutter: "clamp(24px, 4vw, 48px)"
components:
  consultation-link:
    backgroundColor: "{colors.v5-wine}"
    textColor: "{colors.v5-white}"
    typography: "{typography.label}"
    rounded: "{rounded.primary}"
    padding: "16px 24px"
  navigation:
    textColor: "{colors.v5-ink}"
  concern-link:
    backgroundColor: "{colors.v5-clear}"
    textColor: "{colors.v5-wine}"
    typography: "{typography.concern}"
  guide-row:
    backgroundColor: "{colors.v5-clear}"
    textColor: "{colors.v5-ink}"
    padding: "16px 0"
  back-control:
    backgroundColor: "{colors.v5-clear}"
    textColor: "{colors.v5-ink}"
    padding: "8px 0"
---

# Design System: Aastha Editorial Folio — V5.1

## Overview

**Creative North Star: "Aastha Editorial Folio"**

This is an explicit owner-pinned refinement of V5, documented from source for `?prototype=v5-1` only. It connects the introduction, real physician and published concern guides through one reading grid and warm paper field. Upright expressive serif type gives topics a different voice from practical Manrope interface text. The default proposition, “Dermatology, with clarity.”, continues the established clinical introduction.

**Source candidate; aesthetic approval pending.** Scope ends at the cover, normal-flow transition, concern experience and short inherited contact close. This is neither a new site-wide visual world nor a release verdict. Root `DESIGN.md` and `.impeccable/design.json` retain their V5 authority. Their pre-existing timestamp drift is noted and left untouched.

Extracted from `home/static/css/editorial-v37-v51.css`, inherited `editorial-v37-v5.css`, `home/static/js/editorial-v37-v51.js` and `home/templates/home/editorial_v37/prototype_v51.html`; read with `PRODUCT.md`, `docs/AASTHA_V51_EDITORIAL_FOLIO.md` and `docs/AASTHA_V51_IMAGE_REQUIREMENTS.md`. Frontmatter owns primitives; `docs/aastha-v51-design.json` holds behavior and component specimens. These records describe implementation intent and values, not measured browser or accessibility certification.

**Key Characteristics:**
- One contained reading grid joins physician, caption and introduction.
- Upright Cormorant Garamond topics pair with Manrope practical text.
- A compact two-column concern index opens real published CMS guides.
- Native scrolling, reversible selection and complete static alternatives.

## Colors

### Primary
- **Aastha wine** (`v5-wine`): inherited display and concern text, consultation fills, link emphasis and keyboard focus.

### Neutral
- **Warm paper** (`v5-white`, `v5-petal`): one continuous cover/index surface, inverse action text and touch highlight. Both inherited names resolve to the same colour here.
- **Charcoal plum** (`v5-ink`): reading text and guide titles.
- **Warm muted ink** (`v5-muted`): reading cues, excerpts and credentials.
- **Paper rule** (`v5-line`): navigation, guide separators and contact boundaries.
- **Muted gold** (`v5-gold`): inherited text selection only.
- **Clear** (`v5-clear`): native control backgrounds.

**The Variant Boundary Rule.** Warm-paper overrides are declared on `:root` in the V5.1-only stylesheet, loaded after V5 CSS for this variant. Do not treat these values as a change to V5 or production defaults.

## Typography

The default display family is the already-loaded upright Cormorant Garamond (600), with Georgia/serif fallbacks. Manrope carries navigation, supporting copy, captions and controls; its source role does not set a new universal body size. No new font file is requested.

- **Cover display:** frontmatter clamp on wide screens; (78px) at up to (1100px), (70px) at up to (900px), `clamp(48px,15vw,60px)` / line-height (1) at up to (600px). Desktop measure is (11ch), mobile (12ch).
- **Discovery headline:** frontmatter role, (42px) at up to (900px), (38px) at up to (600px). Selected-state prompt becomes Manrope (16px), line-height (1.5), zero tracking.
- **Concern names:** frontmatter role, (38px) at up to (1100px), (36px) at up to (900px), (27px) on mobile. Selected name is (52px), mobile (42px). Reading cues use Manrope (12px), line-height (1.5), mobile (1.6).
- **Guides:** frontmatter title role, mobile (25px). Meaningful CMS introductions become excerpts of at most (12 words), (13px) / (1.65), mobile (12px). Generic “Dermatologist-led assessment and personalised care” introductions are omitted.
- **Cover introduction:** frontmatter role, maximum (32ch); mobile (14px), unchanged line-height, unrestricted measure.
- **Doctor caption:** Manrope (16px/600), line-height (1.4), mobile (13px). Credentials use (12px), mobile (11px).

For matched comparison, append `&type=manrope`: display roles use Manrope (500), except the brand retains its explicit (600). The cover becomes `clamp(54px,5.2vw,72px)` / (1.08), (54px) at up to (900px), and `clamp(36px,10.6vw,44px)` / (1.1) on mobile. Append `&proposition=personal` for the preserved “Skin is personal.” proposition. Neither study changes production copy or establishes approval.

## Layout

The centred wrapper has maximum outer width (1104px), including its responsive gutter; desktop interior at that maximum is (1008px). The cover uses twelve columns, a (32px) gap and minimum height (620px), reduced to (600px) at up to (900px). The title and introduction share the left alignment; the physician occupies columns (8–12), with a caption directly below. At up to (900px), the portrait moves to columns (9–12). Navigation heights are (96px), (88px) at up to (900px), and (80px) on mobile.

At up to (600px), the cover has two columns and no minimum height: headline spans both; introduction/action sits beside the portrait; clinic line follows. The physician width is (296px) wide, (240px) at up to (900px), (164px) on mobile with a (100%) maximum. These are the template's responsive `sizes` values.

The concern index uses two columns and three rows on desktop and mobile. Wide gaps are (64px) horizontally and (24px) vertically, mobile (16px) and (24px). The field has a (270px) minimum height. Discovery inner minimum height is (500px), mobile (550px); its desktop top/bottom padding is (48px/32px). Selection expands into a full-width topic and reading grid: (240px) physician column plus remaining guide column, separated by (48px); at up to (900px), (180px) plus remaining space with (32px) gap. Mobile stacks guide routes then the consultation identity. The back control sits beside the clinical question, with a (44px) minimum hit height and (110px) question-side reservation.

**The Normal Flow Rule.** There is no pinned canvas or blank scroll reserve in V5.1. Motion does not increase section height or intercept native wheel/touch input.

## Elevation & Depth

No box shadows are introduced. Scale, paper tone, whitespace and (1px) rules establish hierarchy. Inherited functional layering remains: mobile menu (100), fixed mobile contact bar (400), skip link (1100).

## Shapes

Consultation links use the frontmatter's small corner radius. Portraits remain upright rectangles with natural colour, no filter, blend or retouch. Concerns are open typographic links; guides are ruled rows. No text-input or generic card convention is built in this limited candidate.

## Components

### Consultation and navigation

Consultation links have minimum height (50px), mobile (48px). Mobile action text becomes “Request a visit”; the cover arrow is hidden. Fine-pointer navigation/guide hover underlines text; concern hover underlines its name at (6px) offset. Focus uses a (3px) wine outline at (5px) offset and no transition; active text decoration thickens. Requests use the existing booking route and reception confirmation. The inherited native mobile menu and three-part fixed contact bar remain, with safe-area bottom padding.

### Approved physician identity

Only the active `dr-cheena-langer` Wagtail doctor image is used, unchanged, maximum (296px) on the cover. Existing WebP renditions (`max-300x460`, `max-596x900`) carry real dimensions, `srcset`, responsive `sizes` and high-priority cover loading. A second use is a consultation identity beside guides: image (140px), mobile (64px), lazy-loaded. This byline offers contact with the physician; it makes no article authorship or medical-approval assertion. No additional imagery is introduced.

### Concern guide

Real links point to published CMS routes without JavaScript. Ordinary activation enhances them into a reversible guide selection, while modified clicks preserve link navigation. `aria-expanded`, controlled regions and a live status expose state. Selection focuses “All concerns”; returning restores the previous concern's focus. Guide titles and meaningful introductions remain CMS-derived. The interface gives information choices rather than diagnosis.

### Motion

At viewport widths of at least (1000px), native-scroll transforms begin when the discovery top reaches (65%) of viewport height and finish over (300px) of scrolling. Progress is clamped to (0–1), eased with `1 - (1 - progress)^3`; initial word positions form one horizontal care line using (56px) separation and a (16px) vertical origin. An IntersectionObserver limits scroll sampling; requestAnimationFrame performs updates without a perpetual loop.

Pointer selection may animate once for (240ms), easing `cubic-bezier(.23,1,.32,1)`. Keyboard selection is immediate. Pause, reduced motion, keyboard entry and explicit exploration expose the complete static field; returning from selection keeps that static exploration state. Below the motion breakpoint the index is static. No animation dependency is added or called by this controller; the shared shell's existing runtime remains inherited.

## Do's and Don'ts

### Do:
- **Do** treat Aastha Editorial Folio as an owner-pinned local refinement with aesthetic approval pending.
- **Do** preserve the approved portrait's appearance, identity and attached caption.
- **Do** keep published guide links, visible focus and static alternatives functional.
- **Do** describe physician guide-side identity as consultation contact, without article authorship claims.
- **Do** keep consultation requests subject to reception confirmation.

### Don't:
- **Don't** replace root V5 design authority or propagate V5.1 tokens into other renderers.
- **Don't** restore a pinned scroll reserve or intercept wheel/touch scrolling.
- **Don't** add unapproved imagery, medical claims or new animation runtimes to this refinement.
- **Don't** treat these source records as owner approval or a passed release gate.
