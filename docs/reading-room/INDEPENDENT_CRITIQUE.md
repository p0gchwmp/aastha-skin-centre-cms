# Independent critique — Reading Room and navigation

17 November 2026. This is an independent review of the working frontend, not owner creative approval, publication permission or a release certificate. The artwork30-point gate does not apply to this interaction milestone.

## Evidence and limits

I read the owner's complete Reading Room assignment and inspected the current reading/navigation controllers, their scoped styles, the server-side related-reading helper and relevant templates. I viewed all twenty `critic-captures` images in `audit-artifacts/reading-room-2026-11-17/`: opening, full cover, reading, related reading and menu at1440/768/390/320px. I compared representative before images of desktop/narrow reading, desktop related reading and desktop navigation. Baseline evidence is attributed to `81ad24b4db95d160a0bfc5d7425149b375e62c6e`; the after captures are a working implementation, not proof of a final tested commit.

I also exercised the actual local page `/blog/post-acne-dark-marks/` at `http://127.0.0.1:9002`: desktop chapter selection, heading focus and offset, menu Escape/focus return;320×568 menu booking focus/dock hit-testing; no-JavaScript native chapter navigation; and320×480 forced-colour/reduced-motion chapter stepping. These were limited independent observations, not the main agent's full regression suite. I did not run Lighthouse, a screen reader, physical handsets or native browser-toolbar zoom. The owner's six visual-reference originals were unavailable; no direct reference-image comparison is claimed.

## What materially improves the experience

The article now reads as one centred column rather than a narrow column sharing its width with a persistent index/checklist panel. The18px desktop body and17px phone body are comfortable, and chapter rules and spacing make the medical sections easier to scan without rewriting them. Some long headings still wrap substantially on320px, but they remain legible and the clinical paragraphs have a sensible narrow-phone measure.

The compact chapter compass is useful. Its current title makes the active section explicit, the index remains a native disclosure, and the previous/next controls have clear disabled endpoints. The source uses actual heading positions and article geometry rather than assigning equal progress to chapters. In my desktop jump to “How long do dark marks take to fade?”, the destination H2 received focus at about127px from the top while the toolbar ended at103px. At320×480 with reduced motion/forced colours, a step landed its focused H2 about30px beneath the toolbar. These observed jumps clear the bar; they do not establish every possible browser/font combination.

The related-reading spread is a substantial visual improvement over three equal cards. One primary journal title, two subordinate guide titles, generous unequal columns and the burgundy field create a recognisable closing composition. On phones it becomes a clear vertical reading sequence. Full published titles carry the choices; no invented medical summary is needed. The server helper resolves explicit article links and optional shared CMS categories, filters live/public candidates and excludes held/noindex/hidden destinations. That is a defensible relevance rule; the decorative journal-image topic keys are not being presented as clinical relationships.

The typographic Post-Acne Dark Marks cover remains present at every inspected width. Title, introduction, author and Read the article action precede the phone cover; no rejected illustration has replaced it. This opening is largely preserved, appropriately, because the assignment's main gap was the individual reading experience.

## Navigation and icon review

The menu has a clearer hierarchy than the prior dense two-column treatment: search is immediately available, route labels and short context sit together, and actual clinic/booking entries are retained. The desktop portrait is the existing approved Dr. Langer image. It appears as a blank white block in one capture, but this was a capture timing defect: after a short live wait its image was complete, visible and170px wide. Final screenshots should wait for this lazy portrait to decode rather than present an unfinished state as the result.

The native disclosure model is sensible. Desktop Escape closed the menu and returned focus to its summary. At320×568, the focused booking entry scrolled within the panel, remained above the dock (approximately438px bottom against519px dock top) and was hit-testable; Escape then returned to the summary. These observations support the compact-menu approach without certifying every touch/keyboard journey. The menu's closed/open glyph changes directly under reduced motion, avoiding perpetual icon animation.

Two focused corrections were sent to the implementing agent before final delivery:

- **Moderate icon clarity:** the new standalone header search control initially used a magnifier containing a plus sign, which conventionally suggests zoom-in. Prefer the existing plain magnifier for header search and menu submission. The discovery glyph can remain in browsing contexts. This requires no new library.
- **Semantic check:** both the new menu search form and the search-page form initially had `role="search"` without distinct landmark names. When both are visible on the search page, give the landmarks distinct labels if the accessibility check confirms duplication. Input labels alone do not name the search landmarks.

There are minor decorative double rules between menu rows from inherited top/bottom borders. They are somewhat busy but do not prevent use. The mobile primary related headline is deliberately large and takes several lines; I would retain full readable titles rather than force a tiny type size or arbitrary truncation. These are polish choices, not reasons to restart the page.

## Mobile, fallback and motion boundaries

The closed compass occupies roughly90px in the inspected narrow views, alongside the existing bottom contact dock. It reduces the visible reading window and naturally covers text passing behind it during manual scrolling. The tested focused jumps put headings below it, which is the important functional distinction; do not claim that a sticky bar literally never overlaps any scrolling pixel. The tested native no-JavaScript link changed the fragment to the expected published heading, with controls/progress correctly hidden and no horizontal overflow. The article remained readable.

The motion is appropriately restrained in source: a short menu entrance and native smooth chapter navigation, with global Pause/reduced-motion paths and no heading-by-heading reveal. No new animation dependency or React island is introduced for the reader. The WeakMap ownership and abort/observer cleanup are a coherent improvement over overlapping menu/reading handlers; full teardown/idempotence proof belongs to the final browser evidence, not this static assessment.

## Disposition

The working implementation makes a material, useful editorial improvement and is suitable to put before the owner after the focused final verification and the corrections above. I found no major visual defect requiring a redesign in the inspected views or limited live journeys. Preserve the accepted journal index, artwork/clinical holds and protected Atlas/Folio/booking experiences. The main handoff must still distinguish measured performance/accessibility/parity from this creative judgment, show complete interaction recordings and retain native-zoom/physical-device limitations. This review grants no clinical, rights, publication or deployment approval.

## Correction addendum — 17 November 2026

The original assessment above is retained. I inspected corrected menu captures at1440px and320px and reading captures at390px and320px in `corrected-captures`. The desktop portrait now renders, the plain search magnifier is clearer, and the reading composition remains intact. Source and a live search-page observation confirm distinct “Navigation search” and “Search published pages” landmarks. No new major visual defect is apparent in these corrected views.

At320×568 with reduced motion, I stepped through all seven article headings. The toolbar remained exactly88.78125px high at every title, including wrapped titles. This independently supports the reserved-title/progress geometry correction; it is not a Lighthouse or general CLS measurement. The implementing agent's reported CLS and full accessibility/regression results remain separate evidence, not results certified by this critique.

One bounded search-return edge case remains for the implementing agent to reconcile: beginning at the direct article URL fragment `#medical-information-sources`, scrolling to a settled header, searching for “acne” and using the search return restored the correct fragment and kept the menu closed, but focus remained on BODY and scroll position was0 after the reader controller was ready plus400ms. This occurred in the local Chromium320×568 reduced-motion/touch emulation. A preliminary attempt made before settling header scroll also closed the menu before input; that sequencing attempt is inconclusive. Neither observation certifies physical-handset behavior. The focused-heading restoration claim should be checked against the exact failing direct-fragment journey before being presented without qualification. All independent browser sessions were closed before performance measurements.

These observations call for a focused return-path check, not a Reading Room redesign. Native browser zoom, physical devices, screen readers and performance remain outside this independent correction review. No artwork, clinical or publication approval is implied.

### Factual reconciliation of the search-return observation

The implementing agent identified that `#medical-information-sources`, used in my preceding bounded check, is not an actual heading ID on this page. I independently confirmed that it matches zero elements. The observation is preserved above, but its interpretation as a focus-restoration defect is withdrawn: an invalid fragment cannot identify a heading to restore. That was a review-input mistake, not evidence of an application defect.

I repeated the direct-fragment journey with the existing native `#guide-7` target, “Frequently asked questions”, at320×568 with reduced motion/touch emulation. After menu search for “acne” and search return, the URL restored `#guide-7`, focus was on H2 `guide-7`, the menu was closed and the heading sat at124.34px while the toolbar ended at94.78px. This valid-anchor journey restored the intended focused reading position with approximately30px clearance. No source change is requested from this observation. The browser was closed after the check. The wider testing limitations above remain.
