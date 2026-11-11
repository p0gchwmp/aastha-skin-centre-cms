# Tactile clinical folio — private development milestone

Base: accepted private Care Atlas `f63ba126923e7e28f7ae4b9d126f92126796f6d1`. The owner accepted that Atlas for continued private development, not publication of uncleared imagery. This milestone retains its six compositions and Flip engine. No Cursor or Bencho implementation is imported.

## Focused Atlas refinement

The heading now reads “Concerns & treatments”. The first existing published guide is rendered once in a lead navigation slot. On phones it precedes the unchanged 250/290-pixel artwork frame. On wider enhanced layouts the same anchor is moved back into its original clinical guide list. The native/no-script markup also places it before the image. No destination or concern label is removed, and guide counts include that same single link.

The accepted controller adds only responsive lead placement and a focus safety check against the actual fixed contact-bar height. Moving, pausing, reduced-motion selection, hashing and teardown retain their previous owner. Destroy restores the native lead placement. Mobile keyboard targets receive sufficient scroll clearance; the bottom of the component retains safe-area spacing.

## Reading-column folio

`clinical-folio.html` is mounted above the existing clinical prose only on treatment pages with published section headings and a procedure context. The new wrapper does not alter the source article, canonical, metadata or structured data. The old small sidebar canvas is omitted in this mode.

An original CSS paper jacket uses actual treatment title/introduction, a cloth-like procedural texture, a hinged front/back, a bending fore-edge and layered paper shadows. Decorative printed surfaces are excluded from the accessibility tree; the same source introduction and the actual reading points remain beside the jacket. No clinical fact requires opening it. The full guide is independently present in normal page flow, with direct source-section links.

The existing `visit-notes-v1` disclosure and its six published heading checkboxes are rendered exactly once. Its original V3 controller remains the sole checkbox/status/clipboard owner. The new folio controller owns only physical interaction and presentation. It does not add a checklist, booking controller or request prefill.

On phones, “Expand reading sheet” moves that same disclosure node into a native modal dialog. Reading and expanded heights provide a scrollable, safe-area-aware surface above fixed contact controls. Close, Escape, a downward release and source-section navigation return the same node to its original position. Its in-memory selections and existing listeners are preserved. The inline disclosure remains the static/no-script alternative.

## Motion, input and lifecycle

Native pointer capture provides direct horizontal jacket and vertical sheet gestures. Motion follows the actual pointer with bounded rubber resistance. Release projects measured velocity to an open/closed jacket or expanded/reading/closed sheet. GSAP animates only the small progress model and direct transforms during settling; dimensions are chosen once per sheet resting state. Every new gesture cancels its former settling tween.

Jacket settling uses a restrained 420 ms material turn. Sheet transitions use 220–280 ms. Keyboard actions select immediately. Reduced motion/global Pause keep the jacket open and leave all reading tools usable; sheet height and closing actions become instantaneous. The controller lazy-loads the existing GSAP core near the folio. No Draggable, extra motion library, global dispatcher or dependency is added.

The component owns abortable events, one visibility observer and two possible tweens. Destroy releases pointer capture, stops tweens, closes the native modal, restores the single disclosure, aborts its handlers and disconnects its observer. Actual Chrome event-listener/native-observer tests supplement the visible recordings. The existing checklist listener survives once and remains functional.

API references: [GSAP Tween](https://gsap.com/docs/v3/GSAP/Tween/), [Tween.kill](https://gsap.com/docs/v3/GSAP/Tween/kill%28%29/) and the [native dialog model](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/dialog). The jacket, material, gesture mapping and source integration are original project code.

## Privacy and holds

There is no note transfer to URLs, session/local storage, analytics, a booking field or a backend. Selecting checkboxes changes only their page-local state. Clipboard copying remains an explicit existing user action. Navigation links contain ordinary public section anchors, not selection payloads. The booking consent and one-request WhatsApp workflow are untouched.

All previous artwork rights, medical-review flags, clinical-gallery restrictions, P01/P03/P02-study holds and Derma Dew disposition remain. The P02 typographic cover is retained. No photograph, procedure illustration, patient result or medical claim is commissioned for this folio. Consultation remains ₹500 with one included same-concern follow-up within ten days. The nineteen local-only noindex routes and unresolved clinical decisions are not promoted.

## Evidence and review boundary

The review folder contains before/after at 1440, 768, 390 and 320; actual desktop drag/open/close, touch-sheet, keyboard, reduced-motion and no-script recordings; source patch; source/metadata parity; bundle/gzip measurements; console/network and pointer-capture lifecycle observations; Lighthouse and layout-shift reports. Original diagnostic passes are retained separately. Final movies are checked for nonzero duration, frame count and full decode.

The [independent review](INDEPENDENT_REVIEW.md) identified clipped decorative flap copy and excess sheet heading height. The flap is now blank and sheet headings are compacted. No remaining visual blocker was identified in the corrected working candidate. This is advice to proceed to human Creative Director review, not owner or clinical clearance.

Final checks and full commit identity are in `audit-artifacts/tactile-folio/verification.json`. The complete portable ZIP contains source, reproducible build instructions, private artwork dependencies and the self-contained review board. Clinical-result image binaries, live databases, secrets and production data are excluded. The baseline reading captures use the accepted presentation with the new folio flag off; the Atlas before frames are the archived accepted-checkpoint captures.

Fresh-package reconstruction also exposed an unnecessary legacy media lookup: the v37 restore layer built clinical-result markup even when the rendered V4 page had no v37 destination slot. It now checks for that slot before resolving any legacy image URLs. Actual v37 slots retain their existing replacement behavior. This prevents missing held binaries from breaking a complete private source package, without adding those images or changing clinical content.

Stop here for Creative Director review. No push, merge, Render provisioning, staging, deployment or production CMS mutation is authorized or performed.
