# Studio V4 completion continuation

See [the Batch 2 task register](STUDIO_V4_BATCH_2.md) for the subsequent clinic and physician reconciliation, directory redesign, React Bits study and remaining clinical decisions.

Local implementation checkpoint `492bccdc20dfe9bea9a50a1cf53847f2b447e2bc` on `codex/aastha-v4-completion`. The branch starts at the verified activation checkpoint `8c847e476896f5d3d3a91bacc218dea89e3a04ce`. The source checkout had generated images and review artifacts outside Git, so the completion checkout was created directly from the commit and rebuilt against a disposable public-content seed.

## Inventory and findings

The public sitemap contains 76 URLs. The crawl and explicit probes found 78 live destinations, including search and the unlisted appointment receipt. Every destination returned 200 in local V4. Five slashless probes reached the same trailing-slash destination in both environments. The local Wagtail fixture has 96 published pages, including 19 noindex area routes that currently return 404 on the live site. The fixture has no Wagtail redirect rows. The crawl cannot establish coverage of unpublished or unlinked redirects absent from both inventories.

Both directories were audited by link label, category and destination. All 53 source concern labels and 45 source treatment entries are mapped. Eighteen concern entries share guides. The treatment collection also lists the remaining published treatments that are absent from the live directory's primary groups. The content model still has 52 TreatmentPage records and ten BlogPage records. The live concerns directory links to treatment permalinks, with zero standalone ConditionPage records in this seed. The condition presentation opens on those same permalinks. It leaves a genuine ConditionPage supported if an editor creates one later.

Canonical paths match across the 76 sitemap URLs. Both sitemap URL sets match. Parsed JSON-LD contains no invalid payloads. The matrix records schema type differences and source-only headings and links for individual inspection. The local public content audit reports 62 medical-review warnings, so publishing claims of clinical sign-off would be premature.

The remaining source comparison work concentrates on the physician FAQ, the two branch FAQs and material differences on About, Contact and the Homepage. The chemical peels guide holds two statements about invited faculty activity pending source verification. Common appointment questions returned to Booking using its editable source, with the confirmation answer corrected to match the WhatsApp workflow.

The archived seed and live branch pages advertise additional weekday and Sunday schedules. The completion review fixture follows the owner's supplied 11:00 AM–3:00 PM Karan Nagar and 6:00 PM–8:00 PM Paloura slots and asks patients to confirm availability. The existing V4 renderer reads editable Wagtail hours. Reconcile the disagreement with reception before a hosted snapshot is prepared. The local review also seeds ₹500 and the included same-concern follow-up within ten days.

## Task register

| Source | Batch | Implementation or missing material | Evidence and review |
| --- | --- | --- | --- |
| /conditions/ | 1 | Source headings, descriptions and all patient-language paths restored. Live category filtering and focus previews. | Matrix, directory mapping, browser recording and four widths. Owner review pending. |
| /treatments/ | 1 | Procedure collection with source categories and summaries. Published entries outside featured groups remain discoverable. | Matrix, responsive preview audit and four widths. Owner review pending. |
| /treatments/eczema-atopic-dermatitis-treatment/ and other condition-led guides | 1 | Separate cover composition using the guide’s own chapter anchors and retained body. | Condition screenshots, keyboard and no-script checks. Clinical review fields remain pending. |
| /treatments/fractional-co2-laser/ and procedure guides | 1 | Working visit-notes page fold, chapter indicator and a disclaimer link. | Pointer drag recording, keyboard button and static details tested. Owner review pending. |
| /book-appointment/ | 1 | Booking FAQs recovered from Wagtail. Verify source emergency notice and visible branch access in the next content pass. | WhatsApp request locally intercepted, hours and fee verified against review fixture. Reception must confirm schedule disagreement. |
| /dr-cheena-langer/ | 2 | Reconcile profile FAQ, source links and verified credentials. Keep approved physician portrait and existing editorial profile. | Matrix plus existing profile screenshots. Verify each credential and source with clinic. |
| /locations/karan-nagar/, /locations/paloura/ | 2 | Reconcile published FAQ and branch-specific reception, doctor and procedure hours. Build each branch around authentic media and visit details. | Matrix plus each branch at desktop/mobile. Clinic approval and photography permissions pending. |
| /about/, /contact/, / | 2 | Reconcile source-only sections and direct routes. Prioritise clinic pathways and deeper specialty links before decorative motion. | Matrix plus family screenshots. Review pending. |
| /blog/ and ten journal posts | 3 | All render. Extend the visual programme and related reading. Finish the React Bits interaction study. | Existing Lenis trial recorded. P02 private board and independent critique. |
| /search/, policies and /areas/ | 4 | Review search result context, legal/medical wording and whether the 19 noindex area routes should remain for this release. | Search and policy screenshots, crawl and sitemap comparison. |
| Legacy aliases | 4 | Five slashless redirects verified. Reconcile the owner’s historical redirect export if supplied. | Matrix. Avoid adding duplicate concern URLs. |

## Interaction decisions

- The Bencho Page Peel and supplied FoldingBill study informed the anchored sheet and its release behaviour. The V4 adaptation projects slices of an original paper sheet on Canvas, with a lazy GSAP settle tween. A pointer drag opens a native disclosure containing the existing guide headings. The native disclosure and keyboard button give equivalent access. No source mesh, banknote art, or proprietary component was copied. See [Bencho](https://bencho.dev/).
- Directory previews reveal the selected guide’s own title, excerpt, image and link. Keyboard focus updates the context immediately. Touch users have inline native disclosures. Responsive crops use existing WebP derivatives. Category buttons retain a fragment for sharing, and the original section links work without scripts.
- The project already ships Motion, GSAP/Flip and route-lazy OGL. The browser exercised the existing local-only Lenis comparison on the journal, including a native fragment and reduced-motion teardown. Lenis remains a study. The [React Bits Folder](https://reactbits.dev/components/folder) reference was reviewed. A dedicated working React Bits adaptation remains in the next batch. The supplied Three.js experiment stays in its lab.
- Derma Dew’s optional expression changes and destination controls were checked with the local character switch on. Its clearance remains separate. The public default for the character and V4 remains off.

## Resume locally

Use this branch in the isolated completion checkout. Set `DJANGO_SETTINGS_MODULE=aastha_cms.settings.quality`, remove `DATABASE_URL`, and confirm Django points to disposable SQLite. Run the project asset build and `collectstatic`, migrate and initialize from the published seed. Use `sync_public_clinic_facts --publish-studio-v4-policy` only on the local seed, then set its two review doctor-hours fields to the owner-supplied slots above. Clear the analytics ID in that seed for browser review. Turn on V4 locally and bind to loopback.

- `python tools/audit_studio_v4_content.py --out audit-artifacts/completion` crawls and renders the source-to-V4 matrix. Add `--reuse-crawl` to avoid repeat live requests.
- `node tools/verify_studio_v4_completion.cjs` runs the screenshot and interaction checks with Playwright and axe. Set `STUDIO_REVIEW_URL` to the loopback server and `STUDIO_CHROME_PATH` if using installed Chrome.
- Run the existing Lighthouse route set in both modes. Review the directory photo audit in addition to the threshold summary. Keep local noindex and repeat the SEO audit under public-host test conditions.

The portable review ZIP carries the matrix, evidence, private artwork studies and Git patches. Keep the private artwork outside Django static and media paths. This batch leaves publishing, hosted staging and production operations out of scope.
