# Independent secondary-page visual review

17 November 2026. Review of the working implementation after the accepted Reading Room checkpoint `c628259eb9c7b44cfaa11402c87a158fc1ad47fd`. This is an independent design critique, not owner acceptance, a clinical review, a rights clearance, a Lighthouse report or accessibility certification.

## Evidence inspected

I read the changed Contact, Search and 404 templates, the scoped secondary CSS, the conditional locations marker and the existing `studio-v3.js` branch owner. I inspected representative before/after captures at1440,768,390 and320px in `audit-artifacts/secondary-pages-2026-11-17/{before,working-captures}`. The review included search entry, real results, empty search, reception and locations. I also inspected the preserved About, physician and branch compositions in the baseline evidence. The accepted Aastha publication language remains the reference: Bricolage/Manrope, paper and deep ink, meaningful wine accents, clear native destinations, and composition that follows the visitor's task.

I made a bounded live check on localhost at320×568, reduced motion and emulated touch. The observations below are deliberately narrower than the implementing agent's regression suite.

## Three changes assessed

**Search and recovery:** the original desktop return link sat below the search opening while mobile placed it above; the new explicit grid rows give it one consistent position. Real result titles now carry the primary visual weight, source descriptions have their own readable column on desktop, and the phone version becomes a normal reading sequence. Actual content-type labels help distinguish a treatment guide from a journal article. This is a useful editorial index, without introducing another directory or an invented recommendation engine. The plain magnifier is more literal than the old plus-in-lens glyph. The 404 page was already competent, so retaining its composition and making a small search-landmark/icon correction is appropriate restraint.

**Locations overview:** the original320px opening spent most of its first screen on duplicated schedules, two large selectors and duplicate quick directions. The actual selected address was below the fixed dock. Compact mobile selectors and a single detailed branch dossier now expose a meaningful address in that opening. The retained sand/paper dossier has a distinct wayfinding purpose and does not become a new generic card set. Removing duplicate schedule text from the compact selectors is acceptable because the complete existing schedules remain in the branch dossier and the no-JavaScript markup still contains both branches. This review does not reconcile or approve those schedules.

**Reception:** the old broad three-column tinted panel gave calling, messaging and preparing a request nearly equal weight while branch wayfinding followed much later. The new uneven reception composition makes the real telephone contacts immediately legible and puts actual branch jump links beside the introduction. The wine telephone block is visually stronger and coherent with the Reading Room's continuation spread, while the rest remains quiet. On phones the actual two numbers are readable and the branch choices remain near the opening. No invented photography or decorative clinic representation is needed for this functional page.

These are three targeted improvements rather than three unrelated novelty treatments. Preserving the stronger About, physician, individual branch, homepage and Reading Room experiences is the correct scope decision.

## Corrections requested

- **Moderate mobile polish defect:** the empty-search browse rail at390px shrinks to about191px even though the main column is about346px. `.v12-finder>nav { align-self:start }` survives the mobile flex layout. The mobile rule should restore `align-self:stretch`, so those recovery links use the intended phone column. This does not require a layout redesign.
- **Minor result-heading polish:** the inherited small line beneath the count sits above another full-width line, and “Clear search” unnecessarily wraps in narrow captures. Prefer a single separator and a clear single-line action when the available space permits. Full query text should remain visible and wrap safely.

I found no other major rendered defect requiring a redesign in the inspected working captures. The two requests above should be reconciled against corrected captures before presenting this report as a final visual review.

## Bounded live observations

At320×568 with reduced motion/emulated touch:

- Contact's Paloura native jump set `#reception-paloura`, focused the actual branch article and placed its top at23.56px; the dock began at519px.
- Choosing Paloura in the locations overview set `#visit-paloura`, focused the actual visible branch dossier and placed its top at23.75px. Compare exposed both branch dossiers.
- Empty search's “Edit your search” set `#studio-search` and focused the real search input.
- A simulated doubling of computed text sizes in Contact produced zero horizontal document overflow in that bounded check. This was a text-size stress simulation, not native browser toolbar zoom or proof of every control at every scroll position.
- No page JavaScript error was observed in those bounded journeys. The observation is not a full network or regression audit.

All of my browser sessions were closed after these checks. The separate implementing reports must provide full interaction recordings, exact-source performance, content/metadata/schema parity, no-JavaScript/reduced-motion behavior and final accessibility results. Native browser zoom, physical handsets and actual screen-reader use remain unverified by this critique. No clinical, commercial-rights, owner publication or deployment approval is granted.

## Correction recheck

The original working review above is preserved. I inspected the corrected empty-search390px, result320px and locations320/390px captures, plus the changed CSS. The browse rail now fills the phone column, “Clear search” stays on one line, and the count has one clear separator rather than the inherited extra rule. These focused corrections address the two visual requests.

The implementing agent retained a compact early Directions/Request row above the dossier. This is a sound adjustment to the first working version: an early useful directions action remains available while the compact branch selectors still recover enough space to show the actual address. In a bounded live recheck at320×900, the selected Karan Nagar address ended at805.22px and the fixed dock began at851px, leaving about46px. At390×900 the address ended at794.28px, about57px above that dock. The quick row was visible at both widths. This is an opening-specific geometry observation, not a claim that all content fits on shorter screens.

At320px the corrected browse rail measured276px for a276px content column; at390px it measured346px for a346px column. “Clear search” measured44px high and the document had no horizontal overflow in these two observations. Selecting Paloura focused `visit-paloura`, set the actual `#visit-paloura` fragment and updated the early Directions destination to exactly the same existing map URL as the selected dossier. I found no new major visual defect in these corrected views.

All recheck browser sessions are closed. The implementing agent's reported24 AA/layout states, six enlarged-text cases and throttled404 timing are separate evidence and are not certified by this critique. A real404 can be rejected by Lighthouse because of its HTTP status; that limitation and any separately measured browser timing should remain explicit. The original native-zoom, physical-device, screen-reader and approval limitations still apply. The corrected implementation is suitable for private owner creative review after the final source-bound verification; no publication approval is implied.

### Heading and copy-control correction recheck

A subsequent focused check examined the overview-only heading-order and copy-name correction. At320px and1440px the actual Karan Nagar dossier title is now an H2, with the same text and intentional30px/50.4px display treatment respectively. The actual copy control shows “Copy address” and is named “Copy address for Karan Nagar”, so the visible action occurs in its accessible name. The source conditional retains the homepage's original H3 and name. I inspected fresh browser captures at both widths and found no major visual regression; the320px address still ended at805.22px, with zero document overflow observed at both widths. These are bounded observations, not independent certification of the broader accessibility suite. All browsers are closed again before final performance measurements.
