# Independent review — four page-specific artwork studies

16 November 2026. Review of the working page-artwork batch built on accepted private checkpoint `f3fe598cb4345fab5fd81c51f4fd9c31f971d4b1`. This is an independent art-direction and limited live-interaction critique, not creative selection, medical approval, commercial-rights clearance or release approval.

## Inputs and limits

I inspected the four original PNGs, their four text-only prompts, the route/asset whitelist in `home/studio_v4_page_artwork.py`, the actual Wagtail page compositions on `http://127.0.0.1:8877`, their private captions, the artwork template, stylesheet and optional inspection controller. The owner correction and expansion briefs, existing scene/media registers and prior P02 context warnings informed the review. I did not generate the images or change application source.

The owner's six original look-only editorial illustrations were not available for direct comparison. A bounded search found references to them in `docs/STUDIO_V4_MEDIA_PLACEMENT.md` and the earlier production records, but no identifiable original paths. No raster files were present in the attachments directory; the five `owner-example-*.png` files in the older enrichment archive are printed site pages, not those illustrations. `AASTHA_CODEX_REFERENCE_PACK.zip` contains reference-library documents. I therefore do **not** claim a side-by-side comparison against the six originals. The standard applied here is the owner's written requirement: mature international editorial craft, strong composition, convincing material, distinct page-specific purpose, mobile readability and medically honest association. None of those third-party illustrations was supplied to generation.

## A — Shelter in the Weather / eczema chapter

This has a recognisable visual premise beyond a generic material texture. The carved strokes build movement around a large ochre arch, while deep green/blue masses and warmer clearing establish shelter and contrast. The incision density and uneven ink coverage make the image convincingly print-led. It is materially and compositionally different from the accepted textile panorama and discovery collage.

The actual cover crop preserves both the arch and the surrounding strokes. At phone width, the existing clinical heading, introduction, assessment note and reading action precede the image; it does not make viewing the art a condition of reaching the guide. The modest upward desktop intro alignment is an appropriate refinement to the initial low-set text beside the tall image.

Its association is deliberately indirect. It is a landscape, not an eczema appearance or barrier-repair diagram. The caption correctly names shelter/weather as a metaphor and denies an explanatory medical role. Keep that context. Do not later label this as proof of an environmental trigger, treatment protection or therapeutic outcome. **Worth showing for private creative selection.**

## B — Measured Light / laser hair reduction

This is the strongest departure in medium: brushed charcoal fins, a solid vermilion resin arc, careful edge light and credible contact shadows. The dark petrol presentation gives the chapter its own visual weight without turning it into skincare-product advertising. The crop retains the fins' rhythm and foreground arc on both desktop and phone.

The principal association risk is mistaking the red arc for a beam or the sculpture for equipment. The explicit sculpture caption is necessary. The motion source translates the complete picture; it does not animate the resin separately through the fins, hairs or tissue. That restraint is appropriate. There is no patient, device model, procedural demonstration or outcome claim in the candidate. **Worth showing for private creative selection, with its non-device/non-mechanism context retained.**

## C — Surface and Rhythm / Oily Skin and Acne

The large black current has strong graphic tension against ochre and the smaller oxblood area. The etched grain and irregular ink density give it publication character. It shares the broad printmaking vocabulary of A, but its abstract circular field and dominant black mass are different from A's directional landscape. The image-left desktop page and the clinical title/intro to its right create a different reading composition from the treatment jackets. On phones, title, introduction, author and reading link return before the artwork.

It is not a pore diagram, sebum photograph or visual self-test. The contextual caption correctly avoids those claims. The full-image inspection is useful here because the plate-like texture rewards closer study; the article itself remains outside the interaction. **Worth showing for private creative selection.**

## D — The Colour That Remains / Post-Acne Dark Marks

The aubergine/copper photogram is luminous and visually distinct from the other three candidates. Its unequal contact traces establish a deliberate rising rhythm. Retaining the existing typographic P02 cover and introducing this as a separate complementary print is the right structural decision. It does not replace the accepted typographic opening or promote the older held P02 studies.

This remains the highest-risk association in the set. The glowing red-orange ellipses can evoke microscopy, blood cells or inflamed tissue. That is an interpretive concern, not an assertion that the image is an anatomical diagram. It also echoes the earlier P02 warnings about bruise/blood-like readings. The initial proposal's crop/motion treatment would have heightened that risk. The corrected page shows the entire 4:3 image using `object-fit: contain` at every tested width and removes ambient motion for this study. The full print and immediate caption make its photographic-art context clearer; the two treatment/reading buttons and the underlying P02 composition remain distinct.

Those changes make it a concrete **private candidate for explicit contextual judgment**, not a safe automatic publication choice. The Creative Director and clinician should specifically decide whether the red/copper contact traces are appropriate beside this article. If they read as biology or bruising in context, reject this placement rather than treating a disclaimer as a cure. Do not animate the traces as fading marks, a timeline or treatment response. No replacement medical illustration is recommended or approved by this review.

## Live and responsive sampling

Evidence is in `audit-artifacts/page-artwork-studies/independent-browser-review.json`, its matching script/log, and `after/critic-*` captures. I independently captured all four artwork/caption compositions at 1440, 768, 390 and 320 CSS pixels. All sixteen had zero horizontal document overflow; the D image used full containment throughout. These are actual Wagtail page elements, not disconnected artwork mockups.

The 320px reduced-motion keyboard sample opened D's inspection dialog with Enter, displayed the complete image with `object-fit: contain`, closed with Escape and returned focus to the opener. The 320×600 touch sample opened B, entered enlarged material detail, panned the actual native scroll surface horizontally (`scrollLeft: 85`, 1448px content in a 269px viewport), and closed by touch with focus returned.

An initial one-step synthetic fling followed by only 200ms settling did **not** activate Close on its first tap: the dialog remained open and the detail viewport retained focus. That failure is preserved in `independent-touch-kinetic-scroll-diagnostic.log`; it is not reported as a pass. A slower five-step gesture over roughly 250ms, followed by one second for native scrolling to settle, passed the complete close journey. This is consistent with a native kinetic-scroll cancellation interaction, but the initial observation alone does not establish the precise cause. These emulated checks do not certify physical-phone gesture timing or frame pacing.

At 320×600, native Tab navigation brought the first Patient Concerns guide fully above the fixed contact dock: target bottom 231.8px, dock top 551px. With the root text size doubled to 200%, its rendered text doubled from 22.4px to 44.8px; the target ended at 261.8px with the same dock top and no horizontal overflow. These are focus-clearance checks after ordinary native scrolling, not a claim that every guide fits above the initial fold on shorter screens. Root text enlargement and controlled page scaling must remain distinct from actual browser-toolbar zoom; this reviewer did not verify native toolbar zoom.

The implementation agent's wider content/SEO parity, no-JavaScript, booking/privacy, accessibility, performance and accepted-component regressions are separate evidence. This report does not claim to have independently repeated those complete suites or to have tested every input/device combination.

## Final short-dialog follow-up

The refreshed candidate on `http://127.0.0.1:8879` was independently sampled after the sticky dialog header and neutral **Explore material detail** wording were rebuilt. All four artwork inspectors were opened at 320×480, first at normal text size and then with the root text size doubled. I scrolled each outer modal to its end, hit-tested the visible Close button and closed it by touch. All eight cases retained a visible, hittable Close control, returned focus to the opener and had zero horizontal document overflow. At normal text size the Close target occupied approximately 93.8–137.8px vertically; at doubled text it occupied 215.4–275.3px, within the 480px viewport. The dialog itself remains scrollable, so enlarged text can be read without trapping the user under a remote close control.

The matching screenshots were visually inspected. Evidence: `audit-artifacts/page-artwork-studies/independent-sticky-dialog.json`, its script/log, and `after/critic-sticky-*-320x480-text*.png`. This follow-up verifies the new close/header behavior and medium-neutral wording. It does not relabel controlled text enlargement as native browser-toolbar zoom or resolve D's remaining artistic/clinical-context interpretation.

## Final proportion/cascade follow-up

After the scoped selector correction prevented inherited reading-jacket grid rules from overriding the new study layouts, I visually inspected the refreshed implementation-agent captures `after/{eczema,laser,oily}-{1440,768,320}.png` (nine actual Wagtail frames). A now has the intended broader art-right column; B retains a distinct dark still-life frame and a more balanced text/art split; C has the intended expansive art-left publication composition. At 768px the clinical introductions, complete image context and reading links remain legible in their respective columns. At 320px each page stacks heading, clinical introduction and reading action before the artwork, with a real gap between the actions and image. No overlap, lost clinical text or major new compositional defect is visible in these refreshed frames. These observations supersede the earlier draft proportions; the art-association judgments and approval boundaries are unchanged. This follow-up is visual review of the named captures, not a claim to have repeated the implementation agent's complete final technical suite.

## Responsive-format quality follow-up

After the delivery-only AVIF/700–800px optimization, I sampled A and C again on the actual port 8879 pages at 320 and 390 CSS pixels, using both 1× and 2× device-pixel ratios. The eight samples selected AVIF through the new `picture` wrapper; the 2× samples selected 640px files at 320 CSS pixels and 700px files at 390 CSS pixels. The wrapper and image retained matching frame dimensions, zero horizontal overflow and the intended 58%/44% focal positions. The real clinical reading link remained before the artwork in every sample.

Visual inspection of the compressed phone captures found no major material-quality loss: A retains the cut marks, dark wind mass, arch and ochre clearing; C retains the etched currents, irregular ink density and ochre/oxblood contrast. Fine detail is naturally less distinct in the smaller 1× phone image than in the original PNG, but the editorial premise and material character remain legible. This change does not redesign the art or imply a new clinical interpretation. The implementation agent's separately measured Lighthouse improvement is not an independent performance measurement by this reviewer. Evidence: `independent-avif-quality.json`, `independent-avif-quality-dpr2.json`, matching scripts/logs and `after/critic-avif-*` captures. All four original master files and their approval boundaries remain unchanged.

## Review decision

The four studies provide distinct visual propositions: shelter landscape, precision sculpture, abstract intaglio and photographic contact trace. They are substantive raster artwork rather than icon placeholders. A/B/C are credible private creative-selection candidates. D needs explicit context judgment because material sophistication does not eliminate its biological/blood-like reading risk. No mass expansion should follow this batch before human selection.

The accepted Atlas, Folio, homepage exhibition and directories should remain closed implementation milestones. All artwork rights, owner approval and applicable clinical-context approvals remain pending. The Closed Comedone bitmap retains its separate hold and five outstanding clinician questions; none of these conceptual studies resolves them or authorizes a new anatomical diagram. No push, merge, staging, deployment or production CMS change is authorized by this review.
