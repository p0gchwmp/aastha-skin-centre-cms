# Independent review — targeted visual-pilot corrections

Reviewer: separate Codex critic agent, 16 November 2026. Baseline: `458c9c65c4e820068ea9c926eda43d607776141a`. This is an independent source and visual critique of the correction candidate, not Creative Director acceptance, rights clearance or clinical approval.

The full owner correction assignment in `audit-artifacts/premium-visual-corrections/OWNER_CORRECTIONS.txt` was read. The separate owner-supplied review document with source references/screenshots was not available to this reviewer; no claim is made that it was inspected. The implementation agent has requested its location. This report uses the detailed correction brief, actual current source, actual local Wagtail pages on port 8873, and independently captured screenshots and browser observations.

## A — the exhibition reads as artwork, then a guide index

The panorama now precedes the active guide name, progress and arrows. The new “Published guide index” overline explicitly binds that status to the guide rail. In the live desktop page, the art's bottom preceded the controls by 30px, and controls preceded the guide rail. The original bitmap is preserved; the display crop gives the sculptural pleats and central sweep greater weight without painting over or replacing the right-hand strands. The ordinary full-art link preserves the complete original composition. The nonclinical textile caption remains important because fine fibres can still suggest hair to a viewer.

The new horizontal movement is materially more evident than the old clip/scale treatment. A live ordinary 1000px scroll changed the image translation from approximately -21.85px to -119.02px; measured total travel was 158px at 1440px. This is genuine rendered motion, not a state-attribute check. No pin spacer, forced scroll or empty motion interval was observed. The final implementation adds near-view geometry refresh and observer cleanup, which is appropriate given the preceding accepted cinematic collection's layout changes.

Creative judgment: preserve this direction. The artwork remains the strongest image. Its clearer structural relationship to the guide index resolves the reported misleading heading association. This does not turn fabric into a medical illustration or clear rights for public use.

## B — category authority and differentiated compositions

The source now declares section identifiers explicitly in `CATEGORY_THEMES` in `home/studio_v4_visual_pilots.py`. `publishCategoryArt` uses the selected section's metadata rather than the first guide's inferred theme. The private directory controller separates that category event from temporary guide preview copy. Hover does not publish a new category art event.

All seven treatment categories were exercised in the live desktop browser. Observed mapping:

| Published category | Art state | Clinical preview observed |
| --- | --- | --- |
| Medical dermatology | medical | Acne Treatment |
| Acne scars and resurfacing | acne | Acne Scar Treatment |
| Pigmentation and laser treatments | laser, with pigment companion | Pigmentation Treatment |
| Hair and scalp treatments | hair | Hair Fall Treatment |
| Aesthetic and anti-ageing | aesthetic | Botulinum Toxin & Dermal Fillers |
| Minor procedures and dermato-surgery | medical | Wart, Mole & Skin Tag Removal |
| More published guides | collection | Black Neck & Acanthosis Nigricans Treatment |

The shared medical theme for medical dermatology and minor procedures is deliberate. The mixed pigmentation/laser category gives the laser study a reachable primary role while preserving the pigment paper study as a second visual element. A first pigmentation guide no longer incorrectly selects the pigment art state by accident. Each observed linked guide belonged to its selected category.

A separate live hover check retained `laser` and the same laser image while the clinical preview title changed to “Q-Switched Laser & Laser Toning”. Moving away restored the category's default guide preview. This distinguishes category authority from guide-level exploration. The pointer-arming rule in the source requires actual movement after a category selection; the implementation's complete capture-race tests should remain part of the final evidence.

The new art states are visibly different, not overlapping 1.85× portions of the same collage: wine oval relief, wide sage cloth, tall forest-thread field with vertical type, mineral glass/pigment overlap, plum folded-paper aperture, and complete collage overview. Existing private Batch 5 material studies supply these differences; there is no new mass-generated artwork. The collage remains visible as the complete overview and as a continuous print element in the selected arrangements. Keep those reused studies explicitly included in the rights/context ledger; accepted Atlas function does not approve their imagery for publication.

The former pink under-preview strip is replaced by the design-system paper treatment. Long category labels and guide titles fit in the observed desktop compositions. The vertically set hair category title is distinctive but should remain secondary to the ordinary, horizontal clinical guide heading and link below; those are the accessible reading/navigation surfaces.

## Two directories now have separate jobs

Patient Concerns no longer repeats the treatment collage or its preview panel. The genuine approved physician portrait and two-column concern taxonomy create a more clinical editorial opening. Source destinations remain ordinary guide links, and the treatment page retains the material collection. This is a meaningful family distinction without replacing imagery with generic icon boxes or manufacturing clinic/patient photographs.

Initial phone captures identified an important remaining problem: first guide access at 320px fell below or under the fixed contact dock. The implementation agent already identified this and prepared scoped mobile spacing reductions and a smaller genuine portrait crop. Those initial screenshots must not be presented as the final corrected mobile result. Final mobile closure is recorded below after the restarted page is inspected.

## C — layout and inspection improve; anatomy remains unapproved

At 768px, the caption now stacks its title, clinical-hold label and context. The title takes two normal lines rather than being squeezed beside the hold into four narrow lines. The native dialog enlarges the complete image using `object-fit: contain`; the live 768px view showed the complete drawing and its explicit “Clinical review hold — unapproved anatomy” context. Escape closed the dialog and returned `aria-expanded` to false. The source bitmap remains unchanged and separately gated.

No medical accuracy is asserted. The five owner-identified questions remain for Dr. Cheena Langer: cyst/milium-like spherical shape versus follicular infundibulum; surface roof/opening; hair shaft through the plug; sebaceous duct/orientation and surrounding structures; and surface hairs without apparent roots. No replacement illustration should be generated before the clinician approves a corrected specification. Visual polish and a fitted dialog cannot resolve these questions.

## Review boundary

No implementation files were changed by this reviewer. Independent capture files use the `critic-` prefix; observed category states are in `critic-category-results.json`. This critique is limited to source/visual/browser inspection, not a substitute for the implementation agent's full content/SEO parity, every input mode, no-JavaScript, accessibility, performance, lifecycle, consent and regression evidence. All three pilots await Creative Director judgment; all existing rights and clinical holds remain.
## Interim mobile follow-up

The first scoped compaction was checked on the restarted server at a 900px viewport height. All measured pages had zero horizontal overflow. At 390px, the first 44px guide target ended at 788.7px on Patient Concerns and 820.8px on Treatments, above the dock at 851px. At 320px, Patient Concerns ended at 837.5px and cleared the dock. The 320px Treatment target still ended at 870.3px, overlapping the dock by 19.3px because “Medical dermatology” wrapped to two lines. This finding was sent back before readiness was claimed. The implementation agent has prepared a scoped mobile group-heading adjustment; final closure awaits that restarted render. Evidence: `critic-final-mobile.json` and `critic-final-*-320.png` / `critic-final-*-390.png`.
## Final mobile closure before checkpoint

The restarted render with the scoped heading adjustment was independently measured at 390×900 and 320×900. All four first-guide anchors are complete 44px targets above the fixed dock at 851px, with zero horizontal overflow:

| Directory | Width | First target bottom | Dock top |
| --- | ---: | ---: | ---: |
| Patient Concerns | 390 | 798.0px | 851px |
| Treatments | 390 | 819.0px | 851px |
| Patient Concerns | 320 | 846.8px | 851px |
| Treatments | 320 | 834.1px | 851px |

The 320px treatment group heading is 25.6px and now fits “Medical dermatology” on one line; clinical body text was not reduced. The genuine physician-name links have 24px target height. These measurements close the specific initial dock defect at the tested viewport sizes. Evidence: `critic-closure-mobile.json` and `critic-closure-conditions-*` / `critic-closure-treatments-*` screenshots. This does not promise that every first link fits above the fold on shorter physical screens; ordinary scrolling and keyboard access remain necessary there.

The hover-preview persistence check showed that the selected clinical title/href can remain on the hovered Q-Switched guide while the pointer enters the preview pane; the art remains category-locked to laser. An earlier scripted waitForURL assertion timed out after locator scrolling without recording the final URL. That helper failure alone did not establish a product navigation defect. The implementation agent has since added a real-pointer-delta rule that ignores pointerenter/layout/scroll changes without actual mouse movement. That final JavaScript refinement requires the final browser/race test after rebuilding. It does not change the art compositions or the measured mobile layout. The intermediate helper timeout is retained as diagnostic evidence rather than reported as a pass. A subsequent direct-URL check confirmed the complete navigation: the preview href before clicking and actual page URL after clicking were both `/treatments/q-switched-laser-toning/`, while the art stayed locked to the laser category during guide preview.

A/B/C layout and art-direction corrections are sufficiently concrete for a new private owner review once that final input test and the wider regression/performance evidence pass. All imagery remains review-only. The medical illustration's five clinical questions and separate rights hold remain unresolved; neither this report nor passing tests approves it for publication.
