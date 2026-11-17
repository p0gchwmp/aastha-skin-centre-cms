# Reading Room — local implementation handoff

Baseline: `81ad24b4db95d160a0bfc5d7425149b375e62c6e`, branch `codex/aastha-v4-completion`. Existing untracked assets and evidence are preserved. This batch changes the current Django/Wagtail application; it creates no new site, article, clinical copy or artwork.

## Implemented for owner review

- All ten eligible published journal articles receive a compact chapter compass, previous/next controls, actual-article progress and focused native-heading navigation. The reading column uses a comfortable measure and clear chapter divisions. The article opening, author, cover and phone reading order are preserved.
- An asymmetric wine-coloured continuation spread uses actual links already present in the article. Persisted CMS categories can supply additional published relationships; visual-study topic keys cannot. The server excludes drafts, private/restricted pages, noindex/search-hidden pages and held area routes. Exact CMS titles are shown without invented summaries.
- The existing native site menu gains a restrained entrance, search, current-route context and actual branch/booking entries. Escape restores focus, outside focus/pointer closes it, and short screens keep the menu above the contact dock. Search can return through native browser history to the actual article heading. No interest data or return address is put in a new URL parameter or storage.
- Breadcrumbs are an ordered list of existing Wagtail ancestors. Search and menu controls, chapter icons, related-reading arrows, directions, existing copy confirmation and booking validation use the original icon vocabulary and state-based transitions.

The searchable ten-article journal index, treatment-to-concern mappings, Atlas, Folio, homepage/exhibition, clinical content, consent/WhatsApp controller and image approvals are preserved. There is no additional navigation system, form, checklist or artwork inspector.

## Evidence and limits

The portable review board contains before/after captures at 1440, 768, 390 and 320px, complete desktop and emulated-touch recordings, focused automated accessibility/browser results, source parity, performance comparisons and the independent critique. Final evidence records its exact source SHA; early working reports must not be represented as verification of the final commit.

The focused browser suite checks all ten articles, twelve AA scan states, heading focus/offsets, short-screen dock clearance, search return including a real direct fragment, Escape, article-end progress, FAQ resizing, forced colours, reduced motion, global Pause, no-JavaScript content, controller ownership/cleanup, storage behavior and protected Atlas/Folio/booking/copy interactions. The read-only source check compares all 77 release routes against the baseline; nineteen held area routes stay excluded. It checks exact article HTML, heading text, metadata and JSON-LD and confirms no Wagtail revision writes.

A genuine working mobile layout-shift defect was corrected: wrapped current-section titles changed toolbar height, feeding browser scroll anchoring and geometry observation. Two reserved text lines and a dedicated progress row keep its geometry stable. Earlier failed reports are preserved locally. Two test-harness timing failures were corrected to wait for actual smooth-scroll state and committed clinic navigation. New Django fixtures persist real category relationships and use the modelcluster-supported `id` field.

The independent critic requested a plain search magnifier, distinct search landmark names and waiting for the visible portrait to decode before capture; all are addressed. The critic's initially suspected return defect used a nonexistent fragment. Their preserved addendum withdraws that interpretation and independently confirms the real `#guide-7` return. No invented heading alias was added.

Native browser zoom, physical handset operation and actual screen-reader sessions remain **UNVERIFIED**. Enlarged/short viewport and emulated touch/forced-colour checks are not physical-device certification. Automated AA scans and semantic checks do not establish universal accessibility compliance. Owner creative acceptance remains pending.

## Approval and scope

Completed implementation is ready for private owner review subject to the exact final reports. No artwork, medical-context, commercial-rights or publication approval changes. G1/G2 and H1 stay archived; Post-Acne Dark Marks retains its typography-led cover. Existing private E2/F2 selections stay private. Clinical photography and clinician-review tasks remain separate.

Deferred intentionally: speculative page-transition frameworks, pull quotes without editorial selection, new clinical summaries and additional media. No new frontend dependency, clinical claim, branch schedule, database migration or production mutation. No push, merge, staging or deployment.

## Local replay

Use the existing sanitized local fixture and installed dependencies. Build with `npm --prefix frontend run build`, collect static assets, then serve using `tools.studio_v4_selected_articles_settings` on localhost only. Do not substitute a hosted database. The portable board itself opens offline without Django. Its source patch applies to the baseline above; compiled frontend assets are also included for inspection. Test tools live in `tools/*studio_v4_reading_room*`; fixture databases, credentials and unrelated private artwork masters are excluded from this package.
