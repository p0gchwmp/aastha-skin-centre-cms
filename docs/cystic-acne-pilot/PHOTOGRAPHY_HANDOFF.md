# Aastha — two-branch photography handoff

**Preparation only. No new branch photograph has been received or approved.** Photograph the real, confirmed branch; never substitute the other branch or a stock/generated building. Confirm the entrance with reception before shooting. Existing hours and clinical records are outside this photography assignment.

## Required shots

| Branch | Required filename | Photograph and framing |
| --- | --- | --- |
| Karan Nagar / Amphalla | `aastha-karan-nagar-exterior-horizontal-YYYYMMDD-01.jpg` | Wide 4:3 horizontal street approach, slightly oblique at normal standing height. Show the complete real entrance, legible sign and enough real surrounding frontage to recognise arrival. Keep verticals straight without changing the building. |
| Karan Nagar / Amphalla | `aastha-karan-nagar-entrance-vertical-YYYYMMDD-01.jpg` | 3:4 vertical door/threshold detail. Keep sign and door in the same frame; leave room around both for phone framing. No patient or passer-by identity. |
| Paloura | `aastha-paloura-exterior-horizontal-YYYYMMDD-01.jpg` | Wide 4:3 horizontal, frontal eye-level view. Include the real sign, complete entrance and useful address context. Independently identify this branch; do not reuse Karan Nagar. |
| Paloura | `aastha-paloura-entrance-vertical-YYYYMMDD-01.jpg` | 3:4 vertical threshold, door and sign relationship. Avoid tightly cropping away the entrance or obscuring it with parked vehicles. |
| Either branch, optional only with permission | `aastha-{branch}-empty-reception-horizontal-YYYYMMDD-01.jpg` | Empty entry/reception with useful arrival context. Capture only if genuinely helpful and explicitly authorized. No staged procedure, invented equipment or implied availability. This is a reserve photograph, not an existing second CMS slot. |

## Capture and delivery

Deliver original, unresized camera files. Horizontal sources should be at least **4000×3000px**, vertical at least **3000×4000px**. Keep RAW files if available and supply high-quality sRGB JPEGs. Use the actual capture date in filenames; send numbered alternatives only when materially different. Do not upscale a small image to meet these dimensions.

Use even daylight: bright overcast or a time when the frontage is naturally lit. Avoid harsh direct sun, deep sign shadows, blown highlights and night reflections. Expose for readable signage and the entrance; keep interior highlights controlled. A tripod/steady camera is preferable to strong HDR. Do not use filters, sky replacement, AI object removal, beautification, altered signage or a recreated facade. Ordinary colour/exposure/lens correction must preserve the actual scene; retain the untouched original separately.

Arrange an empty capture window. Keep patient records, names, faces, prescriptions, monitors, appointment boards, number plates and private rooms out of frame. Ask staff to clear sensitive material before capture; do not rely on blur as the consent process. Obtain documented permission for any identifiable person who must appear, or retake without them. Retain sensitive originals only in the clinic's controlled archive, not a public upload or this code repository.

## Rights record to accompany each selected photo

Supply filename, SHA-256, branch, capture date, photographer name/contact, original source file, clinic authorization and a signed licence/ownership record. The licence must state permitted website/publication use, territories/duration, permission to resize/crop/encode, required credit and any restrictions. Record model/property permissions where applicable. Payment, clinic possession of a JPEG and a draft upload do not by themselves establish website rights. Do not mark a photo approved while any required record is missing.

## Existing Wagtail contract and safe integration

The existing slot is **Snippets → Clinic locations → the exact branch → `hero_image`** (`ClinicLocation.hero_image`, a nullable Wagtail Image foreign key). Each `ClinicPage.clinic` points to its branch. The renderer uses `complete_clinic.hero_image`; the branch template conditionally emits a figure only when the field is populated, after address/consultation/directions actions. An empty field produces no placeholder box. There is one hero slot per branch; there is no invented second-gallery or image-approval field.

The current template uses Wagtail `srcset_image`, widths 400/640/960/1280, WebP, declared dimensions, lazy loading and a branch-name caption. Do not claim it already provides AVIF or an automated clinical/rights workflow. The linked snippet is read directly during rendering; treat changes to its media association as potentially visible. Do not rely on a draft badge alone to isolate a new image. Ordinary Wagtail media/rendition URLs may be public even if a page is unpublished. A restricted admin collection is not a private-media delivery gate.

1. **Before upload:** verify source, licence, permissions, correct branch and privacy. Keep rejected/uncleared material in a controlled private archive. Record separate rights, identity/context and owner selection decisions in the intake ledger.
2. **Isolated local preview first:** use the existing sanitized local fixture and local media storage. Upload only a verified photo through Images, set a factual title such as “Karan Nagar entrance, [capture date]”, then select it in that branch's `hero_image`. Save/review only in the isolated fixture. Keep the original separately; use the Wagtail focal point carefully and avoid cropping out the entrance/sign. No production upload or snippet change is authorized in this batch.
3. **Review:** show 1440/768/390/320px screenshots. Check actual sign/door recognition, factual caption and descriptive alternative text, keyboard reading order, full-image dimensions, no layout shift and no missing image requests. Reception confirms the photographed branch/entrance. Any claim about equipment, services or hours requires independent clinic verification.
4. **Delivery budget:** retain the native master; aim for an opening photo ≤90KB mobile and ≤180KB desktop. Measure actual selected renditions before promotion. If Wagtail's existing WebP rendition exceeds budget, complete a focused approved delivery adjustment; do not falsely certify the present slot's bytes or install a new library.
5. **Future publication:** requires explicit owner/publication authorization after rights, privacy, context and technical review. An authorized editor would assign only the cleared image to the correct branch and use the established review/publish procedure. Record previous image ID and rollback association. This handoff does not authorize that action or change page automation flags, clinic details, SEO or schema.

## Intake checklist

Keep one record per file: `branch | filename | original hash | date | photographer | licence evidence | clinic identity confirmed by/date | privacy/consent evidence | proposed crop | owner selection | technical preview | publication decision`. Missing approvals remain **PENDING**, never pre-filled as approved. No authentic photo or CMS media record is created by this preparation work.
