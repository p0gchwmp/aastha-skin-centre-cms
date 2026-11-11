# Studio V4 Batch 5 — cinematic editorial candidate

Base: `8d4466088fba8cc1d7daba0477fb27e54ffd59c9`, branch `codex/aastha-v4-completion`. This batch is a local Creative Director review checkpoint. It does not grant artwork or publication approval.

## What is implemented

The treatment collection now uses six distinct, substantial editorial images. Desktop sheets descend into a layered stack and reopen into six published Wagtail destinations. The CSS sticky stage adds 640 pixels of choreography; it has no GSAP pin placeholder. A local pause restores the readable grid. Keyboard focus also restores the grid. The existing global motion preference owns whether motion is allowed. Phones have a native horizontal snap rail, previous/next controls and a current-sheet status. No JavaScript produces a vertical image-led set; reduced motion removes the desktop choreography.

The exhibition is an offset photographic gallery with actual guide titles above its images, published links below, and the existing touch, keyboard and previous/next navigation. Its initial hair study differs from the adjacent collection's initial acne study. The Care Atlas uses large material studies beside clinical information. Both directories retain their current search, category state, guide summaries and all 53 concern labels / 52 treatment entries. Category and focus changes select corresponding artwork. The first preview now matches the first guide. Through 960 pixels, a compact category selector and native optional preview keep guide choices accessible early.

Treatment and article jackets use portrait compositions beside their existing clinical introduction, with chapter links immediately below. The laser opening preserves the optical object's bevel and base. The journal has a substantial lead image. The Dark Marks P02 edition retains its typographic cover and chapter behavior.

## Private boundary and integration

The new presentation requires `STUDIO_V4_CINEMATIC_REVIEW=True` and a loopback host. `tools/studio_v4_cinematic_settings.py` is the explicit local entry point. It uses production-like static delivery and keeps the clinical-results release gate active. A query string cannot enable this mode. Admin routes cannot enable it. The default public renderer continues to use the accepted engineering checkpoint's media policy.

Candidate images are deliberately outside `static/` and `media/`, under `audit-artifacts/completion-batch-5/artwork/`. A whitelisted view serves only selected subject/width combinations on the private local host, with private caching and noindex. The rejected original cream ceramic has no route. The candidate stylesheet is bundled for local review so it does not add another blocking stylesheet request. Cover images are discovered through responsive head preloads; other scenes use lazy loading and shared responsive renditions.

The desktop scroll engine loads only when its wide-screen motion mode is usable. Touch rails and reduced-motion visits use the lightweight native controller. Intermediate 700- and 800-pixel renditions avoid forcing phone and medium-sized gallery slots to download the 960-pixel originals.

Six live guide links and editorial subject keys are the collection interface. `mountCinematicCollection` owns only `[data-cinematic-collection]`; the accepted compact controller remains the fallback owner. Cursor's separate Atlas, tactile folio and icon controllers have not been imported. See [the source compatibility review](studio-v4-batch-5/CURSOR_REVIEW.md).

## Artwork and decisions

Seven text-only generations yielded six candidates and one rejected first study. Full prompts, source originals, checksums and the provider's unexposed model identifier are recorded. No third-party image was supplied as a generator input. No generated person, clinic, device, anatomy or result is represented as clinic evidence. Captions identify conceptual editorial artwork; alt text identifies its actual material subject.

The [approval ledger](studio-v4-batch-5/asset-approval.csv) keeps rights, clinical context and Creative Director approval pending. The [independent review](studio-v4-batch-5/INDEPENDENT_REVIEW.md) rejected the first cream perforated ceramic and supports private advancement of the revised set. Its four initial contextual corrections and final tablet control correction are implemented. A visual critique is not rights clearance or a clinical sign-off.

P01, P03, the three new P02 studies, and Derma Dew retain their separate holds. Approved physician photography, consistent branch panels, readable footer, native icons, booking consent, appointment-request wording, fees, schema, CMS source and public destinations are retained.

## Verification and evidence

The portable review opens at `audit-artifacts/completion-batch-5/review.html`. It includes before/after captures at 1440, 768, 390 and 320 pixels, three collection films with checkpoint provenance, a touch discovery film, distinct motion poses, the artwork originals and provenance, current source changes and verification reports. Full frames are linked rather than hidden in a contact sheet.

`tools/verify_studio_v4_batch5.cjs` checks fifteen routes at four widths, with WCAG A/AA scans at desktop and phone widths, no overflow or broken images, real destinations, stable keyboard focus, touch selection, category filtering, reduced-motion and no-script behavior. `browser-report.json` records the exact geometry, hit-tested links and image bytes. Performance reports distinguish initial navigation from the full discovery journey.

The content comparison reuses the archived source crawl: 102 route records, 76 source and 76 local sitemap entries, five redirects and one remaining partial guide (the two held Chemical Peels faculty statements). The SEO audit retains 62 existing medical-review warnings and zero errors. No content warning is relabelled as clinical approval.

The existing `qa_cms_release` command contains a legacy search-title assertion (“Search the website”). Running it with V4 enabled fails that wording check because V4 uses “Search the site”. The legacy mode is checked separately with its matching flags; V4 search is checked by the V4 contract and browser suites. The initial diagnostic log is retained. The external verification manifest binds the final local commit to the checks actually run after it.

## Task register and remaining owner decisions

| State | Work / decision |
| --- | --- |
| Implemented locally | Image-led H04 Atlas, H05 cinematic collection, H06 gallery, I03 directory previews, J01 journal and T01/C01/A01 appropriate guide jackets. See the twenty-scene status register. |
| Independently reviewed | Raw artworks, corrected actual layouts at four widths, full desktop/touch films and no-script/focus states. Tablet category correction receives a final follow-up review. |
| Pending | Creative Director selection of this visual language, image choices and placements. |
| Pending | Rights/provenance clearance and clinical-context approval for all six generated candidates. The rejected cream ceramic remains excluded. |
| Held | Reception confirmation of day-specific consultation/reception hours, including Sunday. Karan Nagar 11 AM–3 PM and Paloura 6 PM–8 PM remain accompanied by same-day confirmation. |
| Preserved | ₹500 consultation and one included same-concern follow-up within ten days; one consented WhatsApp request draft; reception confirms the visit. |
| Held | Chemical Peels faculty claims, existing medical-review statuses and nineteen local-only noindex area routes. |
| Open | Approved authentic premises/device photography and future owner-approved Cursor integration. |

No Render staging, push, merge, production edit or deployment is part of this batch. Stop at Creative Director review.
