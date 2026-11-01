---
name: Aastha — The Living Editorial
description: Source-extracted design system for the complete loopback-only flagship homepage; production approval pending.
colors:
  fl-wine: "#762844"
  fl-deep: "#4d1830"
  fl-petal: "#ead3d8"
  fl-paper: "#f6f0e8"
  fl-surface: "#e9e0d7"
  fl-ink: "#30262a"
  fl-muted: "#63565b"
  fl-light: "#fffaf2"
  fl-line: "#cfbfb7"
  fl-inverse-line: "#b58495"
  fl-clear: "transparent"
typography:
  display:
    fontFamily: '"Manrope", sans-serif'
    fontSize: "clamp(64px,6.5vw,94px)"
    fontWeight: 500
    lineHeight: 1.02
    letterSpacing: "-.04em"
  headline:
    fontFamily: '"Cormorant Garamond", Georgia, serif'
    fontSize: "clamp(44px,5.4vw,78px)"
    fontWeight: 500
    lineHeight: 1.02
    letterSpacing: "-.025em"
  functional-headline:
    fontFamily: '"Manrope", sans-serif'
    fontSize: "clamp(42px,4.4vw,64px)"
    fontWeight: 500
    lineHeight: 1.1
    letterSpacing: "-.035em"
  title:
    fontFamily: '"Cormorant Garamond", Georgia, serif'
    fontSize: "28px"
    fontWeight: 500
    lineHeight: 1.2
    letterSpacing: "-.03em"
  body:
    fontFamily: '"Manrope", sans-serif'
    fontSize: "16px"
    fontWeight: 400
    lineHeight: 1.65
  action:
    fontFamily: '"Manrope", sans-serif'
    fontSize: "13px"
    fontWeight: 600
    lineHeight: 1.4
  caption:
    fontFamily: '"Manrope", sans-serif'
    fontSize: "12px"
    fontWeight: 400
    lineHeight: 1.6
rounded:
  action: "2px"
  control: "50%"
  image: "0"
spacing:
  fl-space-xs: "8px"
  fl-space-sm: "16px"
  fl-space-md: "24px"
  fl-space-lg: "32px"
  fl-space-xl: "48px"
  fl-space-2xl: "64px"
  fl-space-3xl: "96px"
  fl-space-4xl: "144px"
  fl-gutter: "clamp(24px,5vw,72px)"
components:
  consultation-link:
    backgroundColor: "{colors.fl-wine}"
    textColor: "{colors.fl-light}"
    typography: "{typography.action}"
    rounded: "{rounded.action}"
    padding: "16px 24px"
  consultation-link-hover:
    backgroundColor: "{colors.fl-deep}"
  consultation-link-inverse:
    backgroundColor: "{colors.fl-light}"
    textColor: "{colors.fl-wine}"
    rounded: "{rounded.action}"
    padding: "16px 24px"
  consultation-link-inverse-hover:
    backgroundColor: "{colors.fl-petal}"
  atlas-choice:
    backgroundColor: "{colors.fl-clear}"
    textColor: "{colors.fl-muted}"
    padding: "16px 0"
  atlas-choice-selected:
    textColor: "{colors.fl-wine}"
  rail-control:
    backgroundColor: "{colors.fl-clear}"
    textColor: "{colors.fl-ink}"
    rounded: "{rounded.control}"
    height: "48px"
    width: "48px"
  reading-controls:
    backgroundColor: "{colors.fl-paper}"
    textColor: "{colors.fl-wine}"
    height: "44px"
---

# Design System: Aastha — The Living Editorial

## Overview

**Creative North Star: "Aastha — The Living Editorial"**

A complete editorial homepage combines a recognizable dermatologist, natural texture photography, open clinical indexes and contrasting wine chapters. The page changes reading form rather than repeating one card system: cover, kinetic band, concern atlas, lateral exhibition, doctor monograph, consultation sequence, practice indexes, journal, local directory and practical consultation close. The owner explicitly authorized this full-page scope, superseding the V5 two-scene boundary.

This is a record of the implemented local candidate, not a production design approval. It applies only to `http://127.0.0.1:8011/?prototype=flagship`. Root `PRODUCT.md`, `DESIGN.md` and `.impeccable/design.json` retain their V5 authority. The flagship implementation does not replace those files or promote itself into the default CMS renderer. Its selector requires the homepage, loopback/test host, local review or debug mode, and the enabled v37 flag.

Source authority: `home/static/css/editorial-flagship.css` (including its final cascade), `frontend/src/flagship.js`, `home/templates/home/editorial_v37/prototype_flagship.html`, `flagship_assets.html`, `flagship_photo.html`, `home/templatetags/editorial_flagship.py` and `home/context_processors.py`. Context and provenance: `docs/AASTHA_FLAGSHIP_STORYBOARD.md` and `docs/AASTHA_FLAGSHIP_IMAGE_PROVENANCE.md`. The companion `docs/aastha-flagship-design.json` holds extensions and component specimens. Its synthesized eight-step OKLCH ramps illustrate the panel; they are not additional implemented colours. Exact-SHA browser, accessibility and performance evidence belongs to the review reports; this source extraction certifies no score, release gate or production readiness.

**Key Characteristics:**
- Alternating warm reading fields, confident wine surfaces and captioned natural texture.
- Upright sans-serif functional information paired with selected editorial serif passages.
- Different compositions across ten chapters, connected through shared spacing and colour.
- Server-rendered content enhanced with native scrolling, deliberate selectors and motion controls.
- Existing CMS destinations and reception-confirmed consultation requests.

## Colors

The palette uses wine as both action colour and substantial chapter surface, with pale fields for extended reading. Frontmatter keys retain the implemented custom-property names without their leading dashes. The unused `fl-photo` declaration is omitted from this reusable record.

### Primary
- **Aastha wine** (`fl-wine`): opening type, consultation actions, atlas selection, marquee and clinic chapter.
- **Deep wine** (`fl-deep`): doctor's monograph and fine-pointer primary-action hover.

### Secondary
- **Petal** (`fl-petal`): practice-scope field and inverse-action hover.

### Neutral
- **Warm paper** (`fl-paper`): main reading ground, navigation disclosure and sticky reading controls.
- **Warm surface** (`fl-surface`): exhibition ground and rail scrollbar track.
- **Charcoal plum** (`fl-ink`): reading text.
- **Muted plum** (`fl-muted`): subordinate text and unselected atlas choices.
- **Warm light** (`fl-light`): text on wine and inverse actions.
- **Paper rule** (`fl-line`): pale-field separators and progress tracks.
- **Wine rule** (`fl-inverse-line`): separators on dark chapters.
- **Clear** (`fl-clear`): native control backgrounds and non-intercepting progress overlay.

**The Chapter Contrast Rule.** Treat wine as an authored chapter surface as well as an action accent; preserve explicit light text on dark fields and readable ink on pale fields.

## Typography

**Display / Body Font:** locally hosted Manrope. **Editorial Font:** locally hosted upright Cormorant Garamond, with Georgia/serif fallback. The font-face ranges are (400–800) and (400–600), respectively; both use `font-display:swap`. Only Manrope is preloaded. The intentionally narrow local Latin font assets remain as implemented; this document does not authorize a font replacement.

The opening and functional chapters use the sans-serif. Exhibition, journal, doctor and closing statements use the editorial family. The frontmatter records reusable desktop roles; component overrides are real composition choices rather than a single mathematical scale.

- **Display:** opening H1 uses the display role; tablet (601–1000px) becomes `clamp(48px,7.4vw,68px)`, mobile (up to 600px) `clamp(40px,11.7vw,66px)` with line-height (1.04). The H1 remains natural text and immediately visible.
- **Headline:** general editorial H2 uses the headline role. Functional atlas, care, scope, clinics and FAQ headings use `functional-headline`, becoming (40px) at mobile widths.
- **Editorial statements:** doctor's title is `clamp(64px,7vw,100px)`, mobile (66px); closing title is `clamp(76px,8.5vw,122px)`, mobile (82px). Marquee is `clamp(50px,6.2vw,88px)`, mobile (48px).
- **Title:** base H3 uses the title role; atlas/exhibition/care titles commonly become (44px), journal (36px), clinic panel (40px). Mobile overrides differ by composition, including atlas (42px), journal (32px) and care (36px).
- **Body:** base reading role is in frontmatter, with a global maximum measure of (65ch). Chapter introductions generally use (13–16px), (34–52ch) and line-height (1.65–1.8); they are not display copy.
- **Action:** consultation text uses the action role, reduced to (12px) in the mobile hero. Navigation is (13px) on desktop.
- **Caption:** photographic descriptions use the caption role. The mobile physician caption remains (12px), with its final (8px) inline-start inset and name at (14px). It is descriptive information, not an ornamental eyebrow pattern.

**The Two Voices Rule.** Use the humanist sans-serif for navigation, functional chapter titles and medical reading; reserve the upright editorial face for the implemented monograph, exhibition and magazine cadence.

## Layout

The centered wrapper has a maximum width of (1440px), with the responsive gutter in frontmatter. This implementation uses chapter-specific fractional grids rather than a universal twelve-column grid. Major section spacing uses the (64px), (96px) and (144px) steps; mobile commonly reduces section padding to (64px).

The desktop hero uses (1.35fr / 1fr), a (48px) column gap and minimum height (684px). A wine plane begins at (62%) of the hero width. The physician portrait is (344px), becoming (280px) at up to (1000px). At up to (600px), the title spans two columns above copy/action and portrait; the wine plane starts at (53%). Portrait width caps at (190px) and shrinks with its column. Caption placement is a deliberate part of the colour boundary.

At widths above (1000px), motion-capable atlas uses a (1560px) stage and sticky plate below the (44px) reading bar. The enhanced plate's final minimum height is (800px). Its index/panel grid uses (.8fr / 2fr), with a two-column media/reading panel. At up to (1000px), the index becomes three columns above the panel; up to (600px), two index columns and a single-column panel replace the desktop scene. Image windows are (400px), mobile (280px). Selection remains explicit; scroll does not choose a diagnosis or concern.

The exhibition is a native horizontal overflow region with proximity snap, (32px) desktop gaps and unequal plates (480px, 360px, 420px, 420px, 480px). Their offsets, image heights, borders and wine surface vary intentionally. Mobile plates use (74–82%) widths with a (380px) cap on the base plate and (24px) gap. The rail keeps its native scrollbar and touch/wheel behavior.

Doctor, care, journal, scope, clinics, FAQ and consultation use distinct two-column proportions; mobile collapses these to vertical readings. Care retains a compact sticky companion with a (108px × 120px) image, stage word and anchor controls on mobile. All five stage articles remain in flow. Reading controls are sticky at the top (44px minimum), not a floating bottom overlay. Mobile quick contact is a fixed three-column bar with safe-area padding; the page reserves (60px) bottom space.

Source breakpoints are (600px), (1000px), (1001px), and a (1600px) wide-hero rule. The latter's earlier minimum-height declaration is superseded by the later hero rule; do not infer a separate active wide-screen layout from it. No-JavaScript content remains expanded; reduced motion removes sticky care and extended atlas staging.

## Elevation & Depth

Depth comes from solid tonal chapters, photographic crops and spatial offset. No shadow vocabulary is established. The final sticky reading bar explicitly has no shadow. Functional stacking places care's mobile companion at (10), mobile menu at (100), reading controls at (200), progress/contact at (300), and skip link at (1000). These values describe overlap management, not decorative elevation levels.

## Shapes

Photographs and editorial plates remain rectangular. Consultation and marquee controls use restrained action corners; rail arrows are circular. Open guide rows rely on single rules rather than boxes. Clip windows contain photograph movement and continuous type; they do not distort the physician image. Icons are inline stroke SVGs. No new text-input component is implemented on this homepage; the existing appointment route owns that form.

## Components

### Consultation actions and navigation

Primary links use wine/light colours, action corners, (16px 24px) padding, a (32px) internal gap and final minimum height (52px), mobile (48px). Fine-pointer hover deepens the primary fill; inverse links use warm light/wine and petal hover. Active links/controls reduce opacity to (.85). Global keyboard focus is a (3px) current-colour outline offset by (5px), without a transition. Mobile uses the shorter “Request a visit” label. Links open the existing request form; they do not confirm an appointment.

The masthead has open desktop text navigation. A native `details` menu replaces it at up to (1000px); its paper panel is (240px) wide. Mobile quick actions provide call, WhatsApp and request routes. The sticky reading strip shows current chapter and the global pause/resume button when motion is available.

### Physician and illustrative photographs

The physician comes from the approved Doctor image selected by the existing `v5_physician` tag. The hero uses Wagtail WebP renditions, dimensions, responsive `sizes`/`srcset`, matching image preload and high priority; the monograph image is lazy. Natural appearance is preserved. The three local illustrative macros use (480/960/1280px) WebP sources, real dimensions, asynchronous decoding and lazy loading. Captions and footer credits distinguish texture photography from patients, procedures or outcomes.

Production gaps remain: an approved environmental physician portrait, genuine branch exteriors/interiors, verified consultation/equipment photography and fuller verified CV material. The shot list and source/licence record are in `AASTHA_FLAGSHIP_IMAGE_PROVENANCE.md`. Existing approved portrait and licensed macros do not establish owner approval for the final production placements. No invented CV, reviews, affiliations or clinical results fill missing material.

### Concern atlas and branch selector

Server-rendered anchors and all panels are present before enhancement. JavaScript shows one panel, updates `aria-expanded`, supports arrows/Home/End, preserves modified clicks and honors a matching initial hash. Pointer selection animates the panel for (240ms), from opacity (.78) and translateY (10px) to settled state. Keyboard selection is immediate. Published, public Wagtail treatments supply guide links. Branch panels use CMS addresses/maps, owner-confirmed slot text and a same-day confirmation note. The navigator is explicitly educational.

### Marquee

The wine type band uses a duplicated, accessibility-hidden visual copy for the continuous (42s linear) loop. It starts paused and runs only when observed and allowed. Global pause, its own held state, hover, focus, offscreen status and hidden-page status can pause it. Reduced motion wraps the original text and removes its duplicate. Without JavaScript the loop never starts. A focusable region and labeled pause button keep its behavior inspectable.

### Treatment exhibition

Native scrolling carries the rail. Buttons advance by (.75) of the viewport width; pointer activation can scroll smoothly while keyboard activation is immediate. Left/right/Home/End support is scoped to the rail itself. Mouse drag waits for horizontal intent beyond (8px) and suppresses accidental link activation after a drag. Buttons expose disabled endpoints; progress and a textual group count follow position. The nearest plate's image is fully opaque; others are (.86). Its (220ms) opacity transition requires both running motion and pointer-motion state. Keyboard navigation removes that state; reduced motion gives every image full opacity without transition.

### Care, journal and practical close

All five care articles remain readable. Intersection observation changes the companion word, image and `aria-current=step`; manual anchors remain available. Word changes use (220ms) opacity/translateY (8px) motion for pointer/scroll interaction, while keyboard selection is immediate. Journal entries link to actual published articles; initialization dates are omitted. FAQ uses native disclosures, followed by an open typographic consultation composition. No testimonial component or rating is synthesized.

### Motion architecture and alternatives

Installed Motion (13.4), native scroll/sticky, Web Animations and CSS provide choreography; no new GSAP, Lenis or WebGL runtime is introduced. Hero title/photo use linear scroll-linked transforms (title 0 to −46px and opacity 1 to .74; figure 0 to −24px). Atlas panel arrival is 32px to 0; macro movement is 10px to −18px at scale (1.12). Motion's supported scroll-animation path can use native ScrollTimeline; source use of `scroll()` alone is not a cross-browser native-path certification. Atlas caption/progress and page-progress callbacks provide reading feedback.

The only entrance is supporting hero copy/caption: (480ms), (50ms) stagger, opacity (.86 to 1), translateY (12px to 0), with the shared `cubic-bezier(.22,1,.36,1)` ease. H1 and physician paint immediately. Setup is deferred through idle callback with (500ms) timeout or an (80ms) timer. Pause cancels authored transforms/selector transitions and holds care; reduced motion removes transitions, animation and sticky choreography. Reading progress and current-chapter feedback remain informational. No-JavaScript preserves full content, native disclosures, anchors, rail overflow and request links. There is no forced intro or scroll interception.

## Do's and Don'ts

### Do:
- **Do** keep this full-page flagship record separate from root V5 design authority.
- **Do** use the approved physician image and clearly caption licensed texture photography as illustrative.
- **Do** preserve published CMS links, natural reading order, keyboard paths, motion pause and static alternatives.
- **Do** use contrasting chapter compositions with the shared palette, spacing and two-family hierarchy.
- **Do** describe consultation as a request that reception confirms, including same-day availability checks.
- **Do** attach actual browser/performance findings to the tested commit before claiming a gate passed.

### Don't:
- **Don't** deploy, promote the flagship renderer, or change production defaults without explicit owner approval.
- **Don't** invent patient results, clinician credentials, reviews, branch photography or clinical efficacy claims.
- **Don't** turn repeated fade-ups, fabricated decorative labels or unspecified input styles into reusable house rules.
- **Don't** equate source-level motion controls, licences or local evidence with production acceptance.

Not canonized or repaired in this documentation pass: previous V5 drift, incomplete production photography/CV material, and any pending exact-SHA QA findings. The local candidate's intentional narrow font assets are recorded, not silently replaced. No source UI edits were made by this pass.
