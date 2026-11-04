# Aastha Signature Edition — enrichment record

Foundation: `7f1d4e49f8192909d9fac5d5b57c7c7643308431`. Branch:
`codex/aastha-flagship-enrichment`. Local rich route: `?prototype=flagship-rich`.
The original `?prototype=flagship` retains its styles, controller, content and
composition. The same server-rendered template and published-data helper supply
both; rich-only fragments, stylesheet and deferred module add the enrichment.
No data migration, CMS revision, media replacement, new dependency or deploy.

## Practical chapter plan and implemented changes

| Chapter | Enrichment | Source / next destination |
| --- | --- | --- |
| Hero | Natural portrait in a light photographic mount, visible credentials, shaped consultation action, separate discovery action | Approved existing physician; doctor / booking |
| Marquee | Larger type, deeper wine band and matching pause control | Existing published concern labels / atlas |
| Atlas | Six differentiated photographic contexts and a stronger selected surface | Existing six treatment groups / published guides |
| Treatment folio | Five descending, differently offset photographic sheets settle into one collection; reverse-scroll and native mobile snap | Existing five exhibition groups / first published guide per group |
| Exhibition | Same drag/touch/keyboard rail with five photographic roles, redesigned previous/next controls | Same published treatments |
| Doctor | Larger editorial title, mounted real portrait, separated areas of practice | Published short biography and owner-confirmed qualification / doctor profile |
| Care | Five distinct photographic states, circular stage navigation and existing five-stage clinical explanation | Existing approved v37 care text / consultation |
| Scope | Asymmetrical photographic spread above the paired treatment index; medical and procedural pathways remain distinct | Existing published guide lists / atlas |
| Journal | Three different thumbnails, staggered magazine composition and longer existing article excerpts | Three actual published articles / full journal |
| Clinics | Visit-planning introduction, stronger active branch, practical addresses/times and directions | Active published ClinicLocation records; owner-confirmed consultation hours |
| FAQ and close | Clearer open-state surface, more comfortable answer spacing, larger open closing composition and refined quickbar | Existing truthful FAQ and reception-confirmed request |

## Verified reference mechanism

On 4 November 2026 the four specified CSS/JS assets were fetched directly from
the original concept preview. v1 CSS defines `[data-reveal]` with opacity zero
and `translateY(26px)`, then `.is-visible` removes that translation. v1 JS uses
IntersectionObserver and unobserves after entry. v2 retains native draggable
exhibition and observer-driven care navigation. The inspected files do not
establish the exact remembered descending sequence. Therefore this is a new,
owner-directed descending composition, not a claimed exact reproduction.

## Image-role matrix and rights

The original uses three illustrative sources plus the approved doctor portrait;
the rich route adds six distinct sources, not merely more renditions. Its atlas
has six source roles; the exhibition/folio has five, care has five distinct
states and journal has three different thumbnails. These intentionally recur
between related chapters rather than pretending to be clinical documentation.

| New source | Creator | Role |
| --- | --- | --- |
| Pexels 7479530 | Angela Roma | Natural hand detail / medical reading |
| Pexels 28994390 | Beyzanur K. | Non-identifying hair-care detail |
| Pexels 7795756 | Alesia Kozik | Personal-care still life |
| Pexels 6690193 | Tara Winstead | Cotton material detail |
| Pexels 7863070 | Kindel Media | Outdoor hand-care illustration |
| Pexels 8989967 | Alena Darmel | Non-identifying skincare-routine detail |

Primary source pages, download URLs, hashes, dimensions, responsive byte sizes,
roles and approval status are in `asset-manifest.json`; provenance sidecars live
beside every rendition. Licence: https://www.pexels.com/license/ (verified
4 November 2026). These are illustrative personal-care images, not Aastha
patients, prescribed routines, procedures, equipment, branches or outcomes.
No endorsement, additional model release or clinical advertising approval is
asserted. Production placement still requires owner/medical review. No face or
doctor likeness was generated, altered or recoloured. Only proportional WebP
encoding and layout crops are used. Existing self-hosted font notices are retained.

## Motion, controls and alternatives

The existing Motion runtime supplies five linear, scroll-linked transform tracks.
Desktop stage: 1900px, sticky composition 820px; each sheet has a separate arrival
interval, rotation and settled offset. It is a bounded narrative, not a wheel
interceptor. Initialization waits until within 800px of visibility. Reverse scroll
reverses the same tracks. Pause cancels movement and exposes every sheet while
retaining stage height. Keyboard focus also exposes all sheets immediately.
Below 1100px or in a short window, the scene uses natural layout; on phones it
becomes a native horizontal snap folio with direct previous/next controls.
Reduced motion uses the static collection. Without JS, the same real links and
images remain in document order. Existing marquee, atlas, rail, care, progress
and pause logic remain present.

Controls use the existing wine/ivory tokens and two font families. Primary actions
have a shaped corner and inset arrow, exploration links use a quiet line device,
rail controls use wine squares, current index choices have a petal surface,
motion controls have a compact outline and disclosures have a visible open
surface. Hover motion is pointer-gated; focus and keyboard actions are instant.

## Material still needed from the owner

Commission Dr. Langer in the actual consulting room (portrait and wide frame),
then one true exterior/entrance and empty reception for each Jammu branch.
Deliver colour originals at least 2400px wide, photographer web-use rights,
doctor/location approval and consent for every recognizable person. Exclude
patient records/screens. Also supply a verified fuller CV if the monograph should
expand. Existing public fixture biography is short; no awards, experience counts,
affiliations, outcomes, prices, testimonials or credentials were invented.

The rights record acknowledges the pending real photographs; the clinic chapter
uses truthful location typography rather than substituting a stock office. This is the remaining production photographic
gap, not a fabricated solution. Public publication still needs creative and
medical approval. No push, Render operation or production data access occurred.

## Evidence

See `audit-artifacts/flagship-enrichment-review/` for five viewport sets,
descending desktop/mobile recordings, full interaction walkthroughs, controls
specimens, rights/contact sheet, exact-SHA tests, axe states, route verification
and matched Lighthouse. The JSON reports, not this design note, own pass/fail
and measured results. Production field INP is not measurable from a local lab.
