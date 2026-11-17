# Search readiness — 18 November 2026

Baseline: `01b09c7cd78f2124b40fe856e77e4d0af278ac9c`, `codex/aastha-v4-completion`. Tracked tree was clean. Existing untracked work and accepted checkpoints are preserved. This is a technical/content-coverage batch, with no frontend redesign, artwork generation or production CMS changes.

## Resolved technical defects

| ID | Evidence in accepted source/build | Implemented correction |
|---|---|---|
| T1 | `home.views._is_public_request` accepted a Render hostname when it was configured as PUBLIC_SITE_HOST. The local misconfiguration probe returned Allow and a Render sitemap while the existing middleware/context correctly marked Render noindex. | Make robots.txt's public-host decision fail closed for DEBUG and Render aliases. The real configured custom-domain behavior is unchanged. This is a reproduced guard inconsistency, not a claim that a hosted service is currently misconfigured. |
| T2 | `/terms-and-conditions/` is a published, indexable source/CMS page, but had no incoming release links and was unreachable from the V4 homepage crawl. | Restore the actual current-site Terms destination in the existing policy navigation. The tag includes only live, public, non-noindex, search-visible pages. Draft/private/held policies cannot leak through the link. No legal copy changes. |
| T3 | The article author/profile subject was typed only Physician, an Organization/MedicalOrganization subtype. Google recommends Person for human authors; Person-specific fields were already on this entity. | Add Person to the same Physician entity's type list. Preserve its @id, name, facts and all existing references. No duplicate person/practice node is created. Keep the existing local qualification safeguard compatible with a type list. |
| T4 | Search and genuine404 pages inherited empty Open Graph/Twitter titles because they have no Wagtail page object. The404 HTML also inherited index,follow. | Give those utility templates explicit social titles and the404 an explicit noindex instruction. Keep HTTP404, native recovery, search noindex and query-free canonical behavior intact. |
| T5 | medicalSpecialty/specialty used the bare literal Dermatology where Schema.org defines a Specialty/MedicalSpecialty enumeration. | Encode the existing specialty as `https://schema.org/Dermatology`, the current enumeration member. No specialty or service is added; no clinical meaning changes. |

Exact files are listed in the checkpoint/patch. No package, JS or CSS changes. The only visible addition is the native Terms policy link. All existing rendered main content, clinical article HTML, titles/descriptions/canonicals of the77 release routes, fees and schedules are compared against the baseline.

## Coverage and checks that already passed

- The current isolated Wagtail inventory has96 live/public records:77 release routes and19 separately held area routes. The release set contains52 TreatmentPage destinations, ten BlogPage articles, two ClinicPage branches and one DoctorPage, plus existing support/index pages.
- All53 concern labels remain mapped to43 distinct existing guides. The treatment directory retains45 original source catalogue labels and seven already implemented CMS reconciliations, giving52 destinations. These are105 directory mappings, not105 missing/new pages.
- All77 release destinations exist. Five source slashless aliases redirect to their existing canonical routes; `/search/` is a utility endpoint rather than a missing CMS page. No broken internal page destinations, broken fragments, duplicate title/description values, duplicate HTML IDs or duplicate structured-data IDs were found in the audited release build.
- The sole remaining orphan is the intentionally noindex confirmation endpoint `/appointment-request-received/`; it should not become a general navigation item. It is also correctly omitted from the sitemap.
- The sitemap contains76 indexable route paths; all19 area routes are absent. A fresh read-only public check returned200 for sitemap/robots/concerns/treatments/journal and confirmed that the live sitemap's76 canonical HTTPS URLs exactly match this indexable release membership.

The local fixture's Wagtail Site record intentionally uses localhost:8000. Its generated XML therefore retains that local origin, while the public-host metadata simulation uses the configured clinic origin. This is recorded as a fixture/configuration distinction, not77 missing pages or proof of a live canonical defect. Before any future cutover, verify the final Wagtail Site hostname/port and PUBLIC_SITE_URL together; this task changes neither.

## Content and AEO/GEO scope

The coverage CSV/JSON ties every current route and directory label to its source snapshot, current CMS record and destination. Existing source-to-V4 comparison markers are historical audit markers, not automatic medical approvals or missing-page verdicts. Source snapshots and their hashes are included in provenance.

The AEO inventory records actual guide introductions, existing headings/FAQ passages, author/reviewer fields and dates. It contains existing text for inspection, not generated answers or rewritten advice. Question headings and native FAQ content remain available without JavaScript. No keyword stuffing, llms.txt, new FAQPage claims, speculative AI schema or ranking promises are added.

Current Google guidance says ordinary search fundamentals remain relevant to AI features and does not prescribe special AI markup. Our work addresses identity, crawl controls, actual links and textual clarity. Google indexing, rich-result display, AI citation and local rankings remain external outcomes, not local test results.

## Validation boundaries

Local schema checks cover JSON parsing, stable/unique entity IDs, canonical references, ordered breadcrumb fields, a resolvable human author and specialty enumeration. They are not a Google Rich Results Test, Search Console inspection, universal Schema.org validator result or indexing certificate. Optional photos/geo/hours/review dates are not fabricated to silence recommendations.

Focused Django tests exercise both existing renderer boundaries and the new guards, private/draft policy exclusion, author identity and utility metadata. Browser checks cover the new policy link's real keyboard/touch path, short mobile dock clearance, no-JavaScript content, search return and representative accepted interactions. Performance is measured on representative affected article/profile/search pages; no all-route field-performance claim is made.

Native toolbar zoom, physical handsets and actual screen-reader sessions remain unverified. No GSC, Business Profile account, rankings or production database were accessed. The public check was unauthenticated/read-only. No push, merge, hosted staging, deployment or production CMS mutation.
