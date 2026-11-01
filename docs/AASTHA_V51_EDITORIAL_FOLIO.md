# The Aastha Editorial Folio — V5.1, 1 November 2026

Scope: composition refinement of the preserved V5 cover, transition and two-step
concern chooser. The owner has explicitly supplied the new direction. No theme
generator, new clinical claims, unverified photo or new motion library.

## Screenshot critique before implementation

- At 1440px, the V5 headline begins at x64, paragraph at x175, photograph at x732,
  name at x1094 and concern invitation at x1177. The changing alignments and large
  distances scatter a single introduction across the screen.
- The name is detached from its photograph. Qualifications look like a marginal
  third object rather than the doctor's identifying caption.
- The concern state uses an approximately 780px composition and 1320px scroll
  stage, with six widely separated words; selected routes occupy only part of the
  right half. Lavender is doing the work of a visual identity without material.
- The same large Manrope silhouette repeats in title, category and selection.
  The mobile version is readable but weakly connected to the physician.

## Refinement contract

Use one contained reading width and shared two-column alignments. Keep the real
portrait upright, under 300 CSS pixels and directly attached to its caption.
Use warm paper, charcoal and existing Aastha wine rather than a lavender slab.
Test upright Cormorant Garamond 600 against Manrope on the same composition.
The serif is already locally loaded, so no new font request is required.

The established “Dermatology, with clarity.” is the default candidate: it names
the clinical discipline and continues the owner's original concept. Compare the
unchanged V5 proposition through `&proposition=personal` before deciding. These
are local prototype variants; production copy is unchanged.

The care line resolves into a compact two-column editorial index. Each concern
has a short meaningful reading cue, then opens the same published CMS routes.
Selection becomes a full-width topic with an approved physician contact byline
and guide titles/excerpts from existing CMS content. No doctor quote, authorship
claim, symptom diagnosis or clinical recommendation is introduced.

Mobile recomposes the cover into a headline and paired text/physician columns.
The guide stays in natural flow, with clear touch targets, keyboard focus,
no-JS navigation, pause and reduced-motion behavior preserved.

## Preservation and review

Start: `00d9d88`, backed up with all refs and the V5 review directory at
`C:/Projects/aastha-v5-safety-20261101`. New local branch:
`codex/aastha-editorial-folio-v5-1`. V5 source files are unchanged; V5.1 lives at
`?prototype=v5-1` in separate template/CSS/controller files. No push/deployment.

The review package records the initial render, substantive correction pass,
font/proposition studies, exact tests/SHAs, comparable V5/V5.1 Lighthouse and
remaining imagery requirements. Stop for owner/creative-lead approval here.

## Corrected browser evidence and type decision

The first render still placed the portrait at the far edge. The correction capped
the reading wrapper at1104px and moved the portrait beside the heading, with its
caption directly below. Cormorant600 roman was retained over the matched Manrope
study for its distinction from utility text. The source is already preloaded by
the shared shell. Neither an italic emphasis nor an added font download is used.

The initial scroll reserve was removed after review: the care line now resolves
over300px as the section enters65% of the viewport, alongside the departing cover,
in normal page flow. Explicit selection, pause and keyboard entry expose the
static reading layout. No wheel/touch interception, smooth-scroll library or
perpetual animation is added.

The initial selected-guide excerpts repeated generic seed introductions and
truncated branch wording. Such boilerplate is now omitted; meaningful custom CMS
introductions remain supported. On mobile, the44px back control shares a row with
the question, and the result titles follow directly. A touch probe exposed an
inherited left-offset on that relative container; `inset:auto` fixes the cause.

V5's files and root design records remain unchanged. The V5.1 token-bearing record
and sidecar are separate under docs. The existing V5 sidecar timestamp drift was
observed, not repaired as a side effect of this refinement.

## Scoped performance correction

Matched local mobile runs exposed an initial LCP regression: V5.1 median5.23s
against V5 median4.86s. The additional stylesheet was blocking first paint on top
of the shared legacy stack. A browser probe disabled only the superseded v24
page layer: cover and selected screenshots were byte-identical at all four
requested sizes, with no geometry change. The inherited text-rendering setting
is retained explicitly in V5.1. A template block now excludes that64KB layer
only on the flag-enabled V5.1 homepage; V5, other routes and flag-off rendering
keep the original stack. No dependency or build step is added. Final matched
measurements and raw initial runs remain in the review package. This does not
close the existing production mobile-LCP issue.
