# Independent creative review — premium visual pilots

Reviewer: separate Codex critic agent. Date: 2026-11-16. Scope: new pilots only, not a reassessment of the accepted Atlas or Folio. This is creative/interaction review, not Creative Director acceptance, a licensing opinion or medical approval.

Evidence inspected: actual original PNGs represented in the page screenshots; `home-draft.png`, `directory-draft.png`, `journal-draft.png`, `directory-mobile-draft.png`; live local Wagtail pages on port 8869; additional critic screenshots at 1440, 768 and 320px; pilot CSS/GSAP controller. The live hair category transition was sampled before, during and after movement: scale 1 → 1.185 → 1.85, with horizontal translation 0 → 20.4 → 93.8px. This confirms actual composition movement, not only a category-state attribute change. Comprehensive automated QA and final interaction films belong to the implementation evidence, not this limited critique.

## A — homepage exhibition

The panoramic textile work is the strongest art candidate. Dense fibre, raking light and the large uninterrupted sweep create physical richness that small repeated card images lacked. Forest/rose/ivory material relates to the existing palette without introducing stock skin macros or fabricated clinical imagery. The full-width panorama followed by source guide captions is a materially different composition from both the collage and journal cutaway.

Initial major defect: the inherited H06 spacing leaves roughly 220px of blank paper above the heading in the draft capture. Reduce the scene's own top spacing; do not change the accepted preceding collection. On mobile, the 400px-high native panorama is convincing and useful, but its horizontal exploration needs a visible cue as well as the accessible label. The caption also joins `installationPrivate review` on narrow screens because a hidden line break supplies the only separation. Correct the spacing.

Keep the artwork caption explicitly conceptual. Its adjacency to the selected “Hair restoration” guide does not make fabric a depiction of hair biology or a treatment result. Controlled scale/framing while scrolling is appropriate; there is no reason to add a long pin or a second scroll controller.

## B — treatment and concern discovery

The continuous collage is a useful counterpoint to the sculptural panorama: contours, translucent colour, filaments, weave and mineral planes form one print rather than six independent cards. Live category selection produces a smooth, visible close framing. The existing directory still supplies the substantive published headings, summaries and links. This is a better relationship between artwork and clinical navigation than an empty constellation.

Initial major defect: the mobile preview becomes a conventional small image beside a dark text rectangle; its first guide link is partly covered by the fixed booking dock at the top-page draft position. At 768px the inherited pink copy container has a large empty upper area. Remove inappropriate inherited spacing/background, give artwork and preview copy a deliberate compact mobile hierarchy, and confirm that the actual guide link has scroll/dock clearance. A readable selected-guide link matters more than preserving an oversized decorative box.

Do not describe material textures as diagnosis or anatomy. The six crops can suggest visual themes; actual suitability and treatment meaning remain in the Wagtail guide. Verify each crop at all four widths: an oversized translate/scale can otherwise expose empty edges or frame the wrong material. The full collage should remain accessible through an ordinary static path.

## C — whiteheads journal opening

The gouache/pencil cutaway is visually distinct and relevant to the article topic. Its warm paper, restrained scientific-book character and complete visible drawing produce a more purposeful editorial opening than a repeated abstract ribbon. The full illustration and the article reading link remain intelligible at 320px. The visible clinical-review hold is necessary and correctly separates the candidate from reviewed clinical teaching material.

This review cannot validate the anatomy. The covered surface/roof continuity, plug size relative to follicle, gland connection and orientation, tissue layering and scale require qualified review. The large central pale structure may be read as a cyst-like cavity rather than a small schematic closed comedone. There are also free surface hair marks and stylised tissue elements. Do not add definitive anatomical labels or imply that the clinician has approved them. If reviewers consider these misleading, commission a corrected medical illustration or targeted revision before public consideration. No amount of interface polish removes that hold.

The detail toggle should inspect the same drawing, not animate blockage, healing, extrusion or a treatment outcome. Its usefulness is secondary to keeping the full drawing and published article available without JavaScript.

## Recommendation

Retain the three distinct art directions for private comparison, correct the A spacing/mobile exploration cue and B mobile hierarchy defects, then recapture. A and B are credible visual-production pilots. C is a credible illustration-style candidate with unresolved clinical accuracy, not publishable medical artwork. The owner must judge all three in the final page compositions; this report does not grant public use or sitewide rollout.

No source implementation files were changed by this reviewer. Additional inspection screenshots use the `critic-` prefix in the pilot evidence directory.

## Follow-up on corrected compositions

Inspected the final `after/home-1440.png`, `home-390.png`, `treatments-390.png`, `treatments-320.png`, `treatments-768.png` and `whiteheads-390.png`. The scene captures intentionally begin below the persistent header. The H06 blank lead-in is substantially reduced and the panorama now owns the desktop composition. Its visible mobile exploration cue resolves the discoverability concern. Directory mobile now places the genuine selected-guide link above the artwork, clear of the fixed dock at both 320 and 390px. The collage has a substantial full-column presence; the empty pink copy panel is removed at 768px. These close the major layout findings from the initial review.

One small typography defect remains visible in the mobile panorama caption: `Conceptual textile installationPrivate review` still needs a separator or real whitespace when the desktop line break is hidden. This is a minor finishing correction, not grounds to restart the artwork or composition. The whiteheads drawing remains legible in its opening with a visible clinical hold; the unresolved anatomical questions above still apply. No additional major visual defect is apparent in these six corrected captures. This follow-up does not independently attest to the implementer's reported accessibility/performance tests or grant creative, rights or medical approval.
