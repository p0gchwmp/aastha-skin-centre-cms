# Three private visual-production pilots

Baseline: `b880f3b25ced00f6afdb6b2341e7aa2fe20fde8a`, accepted by the owner for private Folio development on 16 November 2026. Care Atlas remains accepted. This assignment does not reassess or replace either component. No artwork or public release approval is inferred.

## Rendered visual-gap audit

This is a composition/media audit of the existing scenes, not another clinical content audit. Evidence is in `audit-artifacts/premium-visual-pilots/before/`. Both directory routes, home exhibition and whiteheads opening have four-width comparisons; other families have desktop and phone context captures.

| Existing scene/family | Observed visual gap | Decision for this milestone |
| --- | --- | --- |
| H02/H04/H05 homepage | Image-led direction exists; Atlas and collection are already substantial. Reusing their six studies further down makes the homepage feel like one repeated visual vocabulary. | Preserve existing cover, accepted Atlas and collection. Work only in H06. |
| H06 exhibition | Repeated separate art rectangles and large inherited top spacing. | One continuous panoramic textile installation, with published guide groups beneath. No pin spacer. |
| I01–I03 treatments/concerns | Valuable search and native source taxonomy; repeated subject studies do little to connect category changes into a coherent image system. | Continuous original collage; existing selection owner emits an art-only event. Mobile link precedes substantial artwork. |
| T01/C01 guide openings | Six symbolic studies repeated across many specific subjects. Useful reading/booking/accepted Folio already present. | Preserve. A later medically reviewed illustration commission could address selected subjects; no mass generation now. |
| J01/J02 journal | Visually strong feature, but abstract pigment subject repeated in editorial context. Individual whiteheads opening uses an unrelated fold. | Pilot C on the existing whiteheads article only. Journal index and P02 typographic cover remain intact. |
| D01 physician | Genuine approved portrait is a relatively small white-background image in a broad text-led composition. | Future owned photographic art direction; never fabricate the physician or consultation. No change now. |
| L01/L03 clinics | Openings rely on address/hours panels rather than a compelling arrival image; Karan Nagar and Paloura still feel visually sparse. | Requires genuine verified branch/arrival photographs. Do not generate clinic interiors or disguise conceptual work as a place photo. |
| B01–B03 booking | Intentionally functional type/form layout with a reception-confirmation panel, rather than image-led exhibition. | Preserve task clarity and privacy; gratuitous artwork would compete with form completion. No new form/controller. |

## Actual artwork and page composition

A, **The Loom of Light**: 1942×809 original textile panorama. H06 uses the actual bitmap across the reading width. Desktop GSAP varies scale and reveal inset during ordinary scroll, without pinning. Phone uses native horizontal overflow at a deliberate 400px height, visible exploration cue and ordinary full-art link. Published exhibition guide links remain in their original Wagtail order.

B, **A Field of Possibilities**: 1086×1448 original continuous printed collage. Six material regions support different category framings. Wagtail supplies categories, guide title, summary and destination; the existing directory remains the sole selection/filter owner. A custom `studio:guide-preview` event carries only local art theme/full-view/animation intent. A dedicated artwork owner performs the interpolated framing; it does not create another filter, booking or checklist controller. Phone presents a real selected-guide link before the full-height collage. Native no-JS category jumps, all 53 concern labels and all 52 treatment entries remain.

C, **Closed comedone — illustration study**: 1448×1086 gouache/pencil educational candidate, shown only on `/blog/whiteheads/`. It has a separate medical-art setting and a conspicuous clinical hold. The optional detail control inspects the same picture; it does not animate disease, healing or treatment outcomes. Original article prose, author, reading link, chapters and schema are unchanged. Clinical review must resolve roof/plug proportions, follicular/gland anatomy and tissue scale before any publication decision.

Three text-only generation requests, three originals. None of the owner's six editorial references, Bencho assets or third-party source images were generator inputs. Responsive export only resizes/reencodes; it does not semantically edit anatomy or invent outcomes. Exact prompts, provider disclosure, original paths, hashes and output dimensions are in `artwork/provenance.json` and `artwork/renditions.json` in the review package.

## Source interfaces and privacy

`home/studio_v4_visual_pilots.py` and its template tags expose three whitelisted, loopback-only private assets. `STUDIO_V4_VISUAL_PILOTS` defaults absent/off. The private settings inherit accepted Atlas/Folio settings; C additionally requires `STUDIO_V4_MEDICAL_ART_REVIEW`. Query parameters cannot promote artwork. Media is outside public static assets and returned with private caching and `noindex, nofollow`. Public hosts and admin cannot enable it. No model fields, revisions, image database records or production CMS data are written.

Three namespaced templates and `studio-v4-visual-pilots.css` create distinct compositions. The directory artwork has an early matching desktop/tablet preload, accurate column sizes and intermediate 700/800px renditions; screen renditions use AVIF with a WebP fallback and controlled compression while the original and full review image remain intact. On phones its existing title precedes the full image, and native lazy loading keeps the below-fold poster from competing with the selected guide and opening text. These changes correct the measured late/oversized mobile image request without removing the artwork. The pilot stylesheet bundle includes accepted Atlas styles on home; treatment guide Folio bundles stay unchanged. Only the four pilot routes choose this bundle. The existing root loads a small artwork module only if a pilot host is present. It reuses installed GSAP core, loading it on the first animated directory/detail action while static/reduced-motion reading uses native transforms; an import revision guard lets newer selections, Pause and teardown win over a pending load. The homepage panorama shares the existing engine for continuous scroll. No new dependency, Draggable, ScrollTrigger or unrelated library is introduced by this owner.

`studio-v4-visual-pilots.js` owns one optional controller per root, abortable listeners, tween replacement/completion, scheduled scroll frame and media-query cleanup. It handles Pause and reduced motion, native touch panning, static/full-art alternatives, async disposal and teardown. Directory ownership stays in `studio-v4-directory.js`. Accepted Atlas and Folio controller files are unchanged.

The new module uses no network API, analytics, storage, cookies, patient fields or URL serialization. Existing category hashes and explicit full-art links contain no patient or clinical-interest notes. The existing motion preference is the only observed storage write. Booking/WhatsApp consent and the reception-confirmed request workflow remain unchanged.

## Verification and review boundary

The review board, exact Git patch, browser reports, all four viewport comparisons, complete playable films, bundle accounting, Lighthouse reports, source parity, regression logs and independent critique accompany the local checkpoint. Lab results are not physical handset frame-pacing certification. The private review is intentionally noindex; Lighthouse's indexing warning is expected, not a production SEO change.

An initial test invocation incorrectly combined production release mode with renderer-boundary unit tests (including a deliberately unbuilt private lab manifest). It was retained as a diagnostic, then rerun in the correct unit-test settings; actual browser/performance checks continue to use production-like compressed delivery. No threshold or test assertion was weakened. Lighthouse also identified visible-label/name mismatches: the new linked collage now includes its visible title in its name, and the existing brand gains a real separating space. Neither correction changes its visual design or destination.

All three pilots await Creative Director judgment. C also awaits qualified clinical illustration review. All P01/P03/P02 study, Derma Dew, clinical-result rights and nineteen local-only area-route holds remain. No push, merge, Render, staging, deployment or production CMS change is authorized or performed.
