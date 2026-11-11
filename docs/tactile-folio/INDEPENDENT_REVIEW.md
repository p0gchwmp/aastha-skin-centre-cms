# Independent tactile folio and mobile Atlas review

Reviewed on 12 November 2026. The working candidate is based on privately accepted Atlas commit `f63ba126923e7e28f7ae4b9d126f92126796f6d1`. Scope is the authorized clinical folio and the focused mobile Atlas adjustment. Human Creative Director review is the next decision point. Earlier artwork and clinical holds continue.

## Evidence inspected

- Draft closed and open folio captures at 1440, 768, 390 and 320 pixels under `audit-artifacts/tactile-folio/`.
- Draft mobile reading-height and expanded sheet captures at 390 and 320 pixels.
- The clinical folio template, controller and stylesheet, to confirm the relationship of the decorative jacket, source headings and existing checklist.
- An independent visit to current private runtime `http://127.0.0.1:8861/`, in touch and reduced-motion contexts at 390 and 320 pixels.
- Current screenshots saved as `review-atlas-laser-390-runtime.png`, `review-atlas-hair-320-runtime.png`, `review-folio-open-320-runtime.png` and `review-sheet-320-runtime.png`.

The supplied static draft captures precede the small Drag-target styling update. The current runtime was checked separately for that detail. Drag/release and sheet-motion recordings are pending, so this document does not yet give a final motion verdict.

## Folio visual and material judgment

The closed jacket has a convincing cloth surface, a visible spine edge, layered paper and restrained depth shadows. It occupies enough space to read as a substantial object. Its title comes from the clinical page, and its role is reinforced by the adjacent question preparation controls.

At 1440 pixels the jacket and checklist work as two parts of the same reading surface. The full clinical article begins immediately below. At 768 pixels the stacked jacket and checklist retain comfortable measures, although they create a longer introduction to the prose. At 390 and 320 pixels the title, controls and checklist remain readable. The updated Drag target has a defined hit area and material relationship to the jacket.

The opened inside page repeats the published title and introduction. The visual treatment clearly identifies it as an editorial jacket, while the usable checklist sits in ordinary text beside or below it. The interface avoids making the full medical article depend on the decorative jacket.

## Source and reading hierarchy

The six checklist labels come from the published guide headings. Each has a checkbox and a distinct Read link. Selecting a discussion topic and following a section link therefore have separate, legible purposes. The existing checklist remains the state and copy owner, and the mobile sheet moves the same node.

The adjacent source title makes the relationship to the fractional CO2 guide clear. The original long article continues below with its section headings and chapter navigation. This is a useful preparation tool rather than a new clinical summary.

## Mobile sheet judgment

Both the 390 and 320 expanded drafts have readable heading labels, distinct checkbox targets and a persistent Close action. The current native dialog renders above the fixed contact dock. Its reading-height state provides a smaller view of the same checklist, and the Expand sheet action makes the larger reading area discoverable.

There is one optional hierarchy refinement. The sheet repeats “Your reading points”, the guide title, “Prepare your questions” and a second instruction block. At 320 pixels these consume much of the initial sheet height. A compact modal header or reduced redundant summary treatment would let more source headings enter the reading-height state. The expanded state remains usable in the reviewed captures.

## Current craft finding

**Open jacket flap text is clipped at narrow sizes.** The 768, 390 and 320 open drafts expose fragments of the back-face sentence along the left clipped edge. This remains visible in the current 320 reduced-motion runtime. It reads as cut-off copy rather than a clean paper edge.

Remove the decorative sentence from the narrow back face, or place it wholly inside the visible part of the flap. The material shading can carry the back surface without incomplete words. The checklist and published medical content are unaffected.

## Mobile Atlas adjustment

The current 390 laser and 320 hair states put a real published guide link above the artwork. At 320×900, the Hair Fall Treatment link extends from approximately 446 to 498 pixels, well above the contact dock. The inspected page has zero horizontal overflow. The category labels, selected rule and complete artwork context remain clear.

This resolves the reviewed first-guide visibility problem. The mobile Atlas adjustment can advance with the folio candidate for human review.

## Interim disposition

The folio's material direction and source-backed question tool support continuing the private review. Resolve the clipped flap copy and review the actual drag/release and mobile sheet recordings before the final motion disposition. This document grants no owner, clinical or rights approval.


## Correction and recorded-motion review — 12 November 2026

The corrected candidate was independently revisited at private origin `http://127.0.0.1:8862/`. The historical findings above describe the earlier candidate and remain intact.

- **Clipped flap copy resolved:** the decorative back face is blank at 320 and 768 pixels. The open surface now reads as paper and shadow without cropped sentence fragments. Current independent captures are `review-corrected-open-320.png` and `review-corrected-open-768.png`.
- **Mobile hierarchy refined:** the compact sheet headings expose three useful source headings in the 320-pixel reading-height state. Close and Expand sheet remain distinct. The full source title and separate checkbox/Read actions are retained. Current capture: `review-corrected-sheet-320.png`.
- **Atlas objective retained:** the refreshed `after/atlas-{specialty}-320.png` captures for all six specialties were inspected together in `review-final-atlas.jpg`. The first published guide precedes each artwork, remains above the contact dock, and has a meaningful destination. The artwork remains prominent with its conceptual-art caption.

### Recorded motion evidence

Frame sequences were extracted and inspected from the refreshed `desktop-drag.webm` and `mobile-sheet.webm`, including the hinge turn, return, pause/interruption, upward sheet pull, settling, scrolling, downward dismissal and restored checklist state. Review contact sequences are saved as `review-final-desktop.jpg` and `review-final-mobile.jpg`. Earlier keyboard, reduced-motion and no-JavaScript recordings were also sampled, and their behavior was checked against the controller and completed report.

The jacket has a stable spine origin and continuous perspective poses. The edge bend and restrained shadow give the turn a material purpose. The 420ms jacket settle is longer than ordinary interface feedback, but is justified here as an occasional, directly manipulated analogue object; access to the checklist and prose does not wait for it. Keyboard actions settle immediately. The sheet has a coherent lower-edge origin and a bounded pull, then settles without a second decorative bounce. Its 280ms opening/resize and 220ms dismissal are appropriately quicker than the jacket turn.

| Earlier evidence or concern | Current evidence | Review outcome |
| --- | --- | --- |
| Open flap exposed cropped words | Blank back face at 320 and 768 | Resolved visually |
| Sheet header consumed much of the initial reading area | Three source headings visible at 320 reading height | Adequate for private human review |
| Initial touch test did not reach the elastic boundary | Corrected longer touch gesture reaches resistance and settles expanded | No remaining boundary failure in the completed report or sampled sequence |
| Initial Atlas check treated the full figure and bitmap as the same height | Current captures preserve the prominent figure, image and caption; first guide is visible above it | No visual size regression found |

The refreshed `browser-report.json` for origin 8862 records zero failures, six layout/sheet scenarios, zero console findings, no horizontal overflow or broken images in the four page widths, one checklist, and retained full prose. It also records native-modal keyboard containment and restored focus, reduced-motion/no-JavaScript behavior, all six mobile Atlas guide/dock checks and three controller destroy/remount cycles. `browser-final.log` and `atlas-regression.log` are empty-success logs. The earlier `browser.log` retains the initial diagnostics and is not the final result.

### Final limited disposition

**Advance to the human Creative Director's private review.** No remaining visual blocker was found in the inspected candidate. The tactile material direction, single source-backed question checklist, optional mobile sheet and focused Atlas refinement form a coherent local proposal. No further design reset is recommended before that review.

This judgment is based on rendered pixels, runtime spot checks, sampled recording trajectories and the completed browser report. It does not certify frame pacing on a physical handset. It grants no owner approval, clinical approval, artwork-rights clearance or publication approval. All earlier artwork and clinical holds remain in force.
