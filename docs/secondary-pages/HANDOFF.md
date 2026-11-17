# Secondary page experience — 17 November 2026

Baseline: `c628259eb9c7b44cfaa11402c87a158fc1ad47fd`. Expected branch verified: `codex/aastha-v4-completion`; tracked tree was clean before implementation. Existing untracked work is preserved; initial inventory is retained with the local evidence.

## Three verified problems and corrections

| Problem in actual baseline | Implemented correction |
|---|---|
| Search returned visitors through a link below the desktop opening but above it on phones. Results and empty states had weak hierarchy; the search glyph suggested zoom. | Explicit grid rows preserve one reading order; actual CMS result titles, content-type labels and unchanged excerpts form an editorial list. Native Edit/Clear actions focus the real search input. The plain magnifier is reused. The already functional 404 composition is retained, with a distinct search landmark and consistent icon. |
| At320×900, large branch selectors duplicated schedules and pushed the selected address below the contact dock. Switching branches did not move reading focus or preserve the selected fragment. | Compact mobile selectors retain full schedules in each dossier. Existing quick Directions/request actions remain. Actual branch anchors now update the fragment, focus the selected dossier and restore on history navigation. Compare/copy remain owned by the existing controller. The new behavior is explicitly scoped to the locations overview; the homepage branch scene is unchanged. |
| Contact's equal three-column tinted panel placed call/message/request at similar weight, with branch wayfinding substantially later. | A reception composition gives actual telephone contacts clear prominence, keeps message/request information readable, and adds native jumps to the two existing clinic address sections. It uses CMS names, addresses and contact data, with no generated media or new claims. |

The eight requested page groups were inspected at1440/768/390/320. About, physician and individual branch pages already have purposeful compositions, approved portrait, clinical context and actions; their templates and rendered main content are preserved. Search's result excerpts and ordering are unchanged. The 404 remains a genuine HTTP404 rather than a successful page pretending to be missing.

## Implementation and dependencies

No package, lockfile, framework, library or image changes. One scoped CSS file loads for Contact, Locations overview and utility search/recovery pages; it does not load on journal, homepage, booking or treatment pages. A small guarded addition extends the existing branch owner in `frontend/src/studio-v3.js`; no duplicate controller, form, checklist, data store or navigation system is created. The shared entry gains only this conditional branch logic. Measured transferred script/CSS sizes are in the performance comparison.

The existing GSAP Flip branch comparison remains intact. New branch movement is native scrolling only when motion is allowed; keyboard/reduced-motion use immediate positioning. No scroll interception, new parallax or decorative perpetual motion. Native disclosures, anchors, links and GET search remain available without JavaScript. No personal/clinical-interest data is added to storage or URL handoffs; the selected branch fragment identifies an existing public section.

## Verification and known limits

The final review ZIP binds screenshots, browser/accessibility results, Django contracts and performance reports to its exact source SHA. It includes genuine before/after pages at all four widths, complete recordings and the independent critique with its correction addendum. Earlier working failures are retained locally and summarized in the package; they are not final passes.

The focused browser suite checks six changed/recovery states at four widths, short320×568 screens, computed text enlarged150%, focus/history/search editing, comparison/copy actions, no-JavaScript operation, forced colours/reduced motion and protected Reading Room/Atlas/Folio/booking interactions. Expected document404 responses are recorded separately from unexpected failures. Actual link/destination data and both branch schedules remain unchanged. The read-only parity check verifies77 release-route titles, descriptions, canonicals, headings, JSON-LD and exact clinical article HTML. Nineteen held area routes remain excluded. Protected source and selected unchanged rendered main sections are compared against the accepted checkpoint; no Wagtail revision writes occur.

A first checkpoint at `5c6cdbf42dcb7fa196b9117ccfbf4ea9c547767f` is preserved. Its Lighthouse run exposed two pre-existing overview semantics defects: H1-to-H3 heading order and a Copy address accessible-name mismatch. The final correction uses real H2 branch headings with the same visual styling and a name beginning with the visible words “Copy address”. Both changes are overview-only; homepage output is unchanged. Explicit heading-order and label/name checks now supplement the original AA-tag scan. Intermediate reports remain available and are not presented as final passes.

The first Django attempt encountered an old asset manifest, not an application assertion failure. The focused runner now builds an isolated current production-style static manifest before running unchanged contracts. An initial browser helper incorrectly treated the hidden desktop dock as visible; its visibility calculation was corrected. Search canonical comparison accounts only for the test server's differing local origin; public release-page canonical values remain exact.

Lighthouse measurements on Contact, Locations and empty Search use two comparable cold mobile runs per phase. **Lighthouse refuses a genuine404 document** (`ERRORED_DOCUMENT_REQUEST`); both failed attempts in each phase are preserved. Actual404 LCP/CLS is instead measured in fresh Chrome contexts with150ms latency,1.6Mbps download and4× CPU slowdown. These measured browser results are explicitly separate from Lighthouse simulation and have no invented Lighthouse score.

Native browser toolbar zoom, physical handsets and actual screen-reader sessions remain **UNVERIFIED**. Simulated larger text, emulated touch and automated/semantic checks are not certification. Independent visual critique grants no owner, clinical, rights or publication approval.

## Owner decisions and holds

- Creative acceptance of the three secondary-page refinements remains pending.
- Existing reception/doctor schedules are retained verbatim; authoritative reception reconciliation remains outstanding. This batch does not verify same-day availability.
- Authentic branch/equipment photography and previous clinician/commercial-rights reviews remain outstanding. No substitute premises or equipment is introduced.
- All previous artwork selection/hold decisions, including archived G1/G2/H1 and typography-led Post-Acne Dark Marks, are unchanged.

No artwork generation, production CMS mutation, push, merge, staging or deployment. Stop for owner creative review.

## Replay

Open `review.html` in the portable package offline. The exact patch applies to the baseline above. Live CMS replay requires the existing sanitized local fixture and installed dependencies; rebuild frontend assets and collect static files before serving localhost with `tools.studio_v4_selected_articles_settings`. No database, credentials or private artwork masters are exported. The before server remains the cached baseline; original Lighthouse runs were captured before building changed assets. Final404 performance evidence uses the actual after server only.
