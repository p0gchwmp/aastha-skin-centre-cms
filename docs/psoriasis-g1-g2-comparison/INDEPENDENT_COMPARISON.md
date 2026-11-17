# Independent comparison — G1 / G2

17 November 2026. **G1 23/30; G2 23/30. Recommendation: neither for creative selection at the 24/30 gate.** G2 is a stronger silhouette and framing proposition, but its improvement in originality is offset by a more problematic possible anatomical association in this medical-page context. This is an independent visual judgment, not a clinician's finding or a commercial-rights opinion.

## Inspected evidence

I read the owner's G2 brief, the existing G1 independent review, and the new exact prompt, generation record, asset hashes and layout record. I directly inspected:

- G1 native PNG, 1536×1024: `audit-artifacts/psoriasis-artwork-pilot-2026-11-17/artwork/originals/G1-intervals-in-blue.png`. Independently checked SHA-256: `d3e8b693e661fd817c732694413dfe25f37de2a3f93d44cb6b947f3e4e892262`.
- G2 native PNG, 1536×1024: `audit-artifacts/psoriasis-g1-g2-comparison-2026-11-17/artwork/originals/G2-the-space-between.png`. Independently checked SHA-256: `0794b51b51754f7c5e90c2a772bfb814c210da83fb112ef9d756a3aefe1cc6d3`.
- Both direct 320×213 WebPs in the new comparison's `artwork/G1/renditions/psoriasis-320.webp` and `artwork/renditions/psoriasis-320.webp`.
- All sixteen actual Wagtail captures under `audit-artifacts/psoriasis-g1-g2-comparison-2026-11-17/G1/` and `G2/`: `psoriasis-1440/768/390/320.png` and `opening-1440/768/390/320.png` in each folder.

The generation record reports one fresh text-only G2 call, no image inputs, no G1 or third-party reference input, zero refinement calls and an unchanged native master. Hash checks identify the reviewed outputs; they do not audit the provider internally or establish commercial rights. I made no generation or editing call. The owner's six look-only reference originals were not supplied to this reviewer, so no direct comparison with those originals is claimed. Other accepted site components are outside this review.

The page captures show browser-delivered AVIF renditions. Their appearance was reviewed in the actual page screenshots; I did not directly decode standalone AVIF files. The supplied layout record is labeled `working`, so these inspected captures do not prove that a final committed SHA passed engineering tests.

## Same six-category, 30-point gate

| Criterion | G1 /5 | G2 /5 | Comparative judgment |
| --- | ---: | ---: | --- |
| Originality and artistic identity | 3 | 4 | G1 remains a familiar crossed-band abstraction. G2 makes one specific, continuous, irregular dark body with unequal holes, cut-in notches and an oblique rising bridge. Its whole form is easier to remember, and the openings contribute to its identity. It is a meaningful alternative, not another crossbar variant. The biomorphic cut-out tradition is still familiar; a new outline does not establish a uniquely authored museum-level work. |
| Linework and contour craftsmanship | 4 | 4 | G1 has rich cross-grain and narrow striations but some mechanically regular filaments. G2's sparse curved incisions follow the larger arcs, and its partly angular outer cuts contrast with smoother interior holes. The edges hold together convincingly. Several bundles of long parallel scratches still feel like applied accent gestures rather than a varied, fully resolved engraving language. Neither warrants a five for master-level line invention. |
| Material texture and print quality | 4 | 4 | G1 offers more varied dry pickup and translucent printed fields, although its deckled paper is emphatic. G2 retains dense matte indigo, lighter incomplete ink pickup and restrained warm paper fibre, avoiding excessive grain. It is quieter rather than demonstrably more sophisticated. G2's large central ink region is somewhat uniform, and physical embossing/ink-pressure depth is subtle rather than unequivocal. These are persuasive imagined prints, not authenticated physical printmaking. |
| Composition and negative space | 4 | 4 | G1's top band breaches the paper edge. G2 resolves that defect: the complete ink form is inside all four edges, with three unequal enclosed apertures and open perimeter notches. The left opening, small upper opening and central opening give a clear dense/open rhythm; the right concavity and bottom notch prevent a simple rectangular mass. Side margins are tighter than top/bottom, and the bottom notch is a more ordinary semicircular bite. This is coherent and substantial, not flawless negative-space architecture. |
| Editorial relevance and visual appropriateness in this subject | 4 | 3 | Both are atmospheric conceptual art rather than explanations of psoriasis. G1's bands have little subject specificity but no strong immediate anatomical reading. G2's perforated, broad irregular mass and unequal holes can suggest a bone or pelvic fragment, especially when its fine ink texture recedes on phones. An industrial cut-out or tool/profile is another plausible reading. These are unintended associations, not literal depicted anatomy or equipment; however, they weaken the requested nonmedical conceptual distance on this particular medical page. The point loss is for the visible contextual ambiguity, not merely because clinical approval is pending. |
| Responsive/mobile visual readability | 4 | 4 | Both remain legible at 320px and at the narrower actual 276px page placement. G2's outline and unequal openings survive more decisively; G1 retains more of a rhythmic printed-field impression. G2's fine engraving recedes and the large mass can read as a cut-out sign/object rather than a nuanced print at that size. Its compact clarity is a real strength, but also makes its possible figurative association easier to see. |
| **Total** | **23/30** | **23/30** | **Both below 24/30. Originality improves for G2 without a craft bonus; contextual appropriateness declines.** |

## G2 framing and composition

G2 clearly avoids G1's intersecting horizontal/vertical bands, grid and repeated crossbars. It is a single integrated ink mass. Its internal openings are materially different sizes, and the surrounding unprinted paper is essential to reading the silhouette. It is neither an all-over texture sample nor a before/after composition.

The native silhouette appears to leave roughly 70px at its tightest left/right edges (about 4.5% of the 1536px width), about 68px above the highest ink (6.6% of height), and roughly 84px below the lowest ink (8.2%). These are visual edge estimates, not segmentation measurements. Thus all edges are visible and the top bleed is fixed, while the exact prompt's approximate 7–10% margin aspiration is not met on the sides. Do not describe all margins as uniformly generous. The form still occupies most of the frame; excessive empty space is not the problem.

The most successful relationship is the diagonal rise from the broad lower-left body to the upper-right projection, held against the large left aperture. The weaker passages are the relatively blunt upper-right termination, fairly ordinary bottom notch, and broad central dark area whose material variation does less visual work than the more active perimeter. G2 is striking at a glance but does not completely escape the appearance of an enlarged biomorphic cut-out.

## Actual Wagtail presentation

Both candidates occupy the same substantial full-frame landscape plate below the title, introduction, assessment guidance and reading/request links. At 1440px, the full print extends below the first viewport; the complete-opening captures show the entire artwork and separate caption. The page does not require viewing the whole print before following Read the guide. No text is placed over the ink.

The 768px views retain a wide plate and separate caption columns. Phones retain the successful text-first order and the complete 3:2 master. The supplied geometry reports identical image rectangles for G1/G2: about 346×231 CSS pixels at390 and 276×184 at320, `contain` fitting, zero horizontal overflow and 12,305 characters of clinical prose. The screenshots visually agree that no extra responsive crop cuts G2's form; G1's original top bleed also remains visible rather than hidden by the layout.

At320×900, both artwork frames finish only about10px above the fixed contact dock at the current scroll position, and captions require scrolling. The full-opening screenshots show that fixed dock crossing part of the lower caption/controls at that captured position. Static captures do not prove those controls are inaccessible; they also cannot establish that the caption and close control remain usable through an actual interaction. That question belongs to the focused browser evidence. I have not run or certified keyboard, touch, modal focus, no-JavaScript, reduced-motion, screen-reader, performance or layout-shift tests. Physical handsets and native browser zoom are not verified by this review.

## Medical-association and rights holds

G2 does not literally show skin, a lesion, plaques, flakes, cracks, a patient, a real device, a treatment mechanism or a clinical outcome. There is no diagnostic key or progression sequence. Its large openings nevertheless plausibly resemble an abstracted bone/pelvic fragment; this is a visual association worth naming, not an assertion that the image depicts anatomy. The shape can also read as a cut-out material offcut or tool-like profile. Its dark-blue print surface reduces realism but does not eliminate those readings at small size.

Dr. Cheena Langer should assess the actual artwork, title, caption and phone/desktop placements for those associations before any clinical-context clearance. Do not reinterpret the openings as skin structure, tissue damage, psoriasis distribution, immune activity, a treatment mechanism or healing. The existing explicit conceptual-art caption is appropriate for a private study, but it cannot establish medical suitability. No instruction to relabel or explain the form as a biological object follows this critique.

Owner creative selection, clinical-context approval, commercial-rights clearance and publication authorization remain separate. Neither candidate receives any of those approvals here.

## Recommendation

**Neither at the current 24/30 creative gate.** Preserve G1 as the unselected original private candidate and G2 as the single fresh private comparison. G2 is the stronger silhouette/framing investigation and deserves a candid owner comparison, but its possible anatomical/tool-like reading is a material contextual drawback. It should not pass merely because it is newer, has intact margins or is technically successful.

No automatic edit, G3, further artwork subject, public activation or publication is recommended or authorized. If the owner later elects to pursue G2, the negative-space silhouette and its associations need an explicit decision; this report is not permission to refine or medically clear it now.
