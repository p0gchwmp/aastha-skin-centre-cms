# Decisions and next phase

These are unresolved requirements, not implied approvals. Existing development acceptance is preserved.

## Clinic / owner / rights inputs

| ID | Exact unresolved input | Disposition |
|---|---|---|
| C01 | Authoritative physician qualification: CMS/schema `MBBS, MD Dermatology` versus accepted visible `MD Dermatology, Venereology & Leprology`. | Owner/Dr. Cheena Langer reconcile the stored credential and approve the exact public wording. No invented credentials or silent replacement. |
| C02 | Ten imported journal publication dates are 2026-11-16; original chronology is not established. | Owner verifies original/migration dates. Import timestamps must not be called medical-review dates. |
| C03 | Actual medical reviewer and date fields are blank in the fixture. | Dr. Langer confirms reviewer assignments and actual dates. Author attribution is not reviewer certification. |
| C04 | Reception-confirmed branch/doctor/procedure hours, including weekday/Sunday differences. | Retain existing CMS values and same-day confirmation. No synchronization/import command to resolve disagreement automatically. ₹500 consultation and one included same-concern follow-up within ten days remain unchanged. |
| C05 | Chemical Peels invited-faculty and other source-held claims lack the exact supporting source/approval. | Keep withheld. Clinical source/owner approval needed before restoration. |
| C06 | Genuine Karan Nagar, Paloura and actual fractional CO₂ equipment photographs, model verification and photographer rights. | No photos received; authentic existing portrait preserved. Existing branch briefs unchanged; no generated substitutes. |
| C07 | Selected/private artwork commercial rights and clinical associations. | E2/Layout B and F2 remain private selections only. E2 pale arch requires bone/teeth/instrument association review. A/C are recommendations for private selection; B association hold; D placement held/typographic cover retained. P01/P03/P02 studies retain their individual gates. No automatic media publication. |
| C08 | Derma Dew commercial rights and context approval. | Default OFF independently of V4. Template toggle verification is not approval. |
| C09 | Final owner page-family/CMS content sign-offs and media-by-media publication decision. | Accepted engineering/private candidates are not final public clearance. G1/G2/H1 unselected and archived; no new generation authorized. |

## Engineering / operator prerequisites

| ID | Gap | Required evidence / owner dependency |
|---|---|---|
| E01 | Preferred private cinematic/Atlas/Folio settings are not the normal production V4 path. | A narrowly scoped private integration batch can define independent public-safe interaction/composition contracts while all held media stay default OFF. Requires owner direction on approved nonmedia presentation; no permission to publish artwork is inferred. |
| E02 | Effective hosted service/branch/environment/origin/storage/runtime/applied migrations unknown. | Explicitly authorized read-only hosted preflight, with secret values omitted. Repository intent is insufficient. No hosted access performed here. |
| E03 | Build couples deployment to CMS initialization and clinic-fact synchronization. | Separate/review migration and content-write steps before hosting; preserve editor-owned data and require C01–C05 decisions before any fact mutation. No full build run against existing databases here. |
| E04 | Production DB + media backup/restore proof unavailable. Local embedded runtime lacks pg_dump/pg_restore. | Provision suitable backup tooling only when authorized/necessary; verify paired backup and isolated restore with operator-accessible recovery procedures. Synthetic local content restore is not production recovery. |
| E05 | Hosted nonpublic staging and recovery rehearsal not performed. | Separate explicit authorization for a bounded, noindex, rights-safe hosted test only after configuration and backups are reviewed. No paid resource creation authorized. |
| E06 | Final preferred public-safe artifact / staging performance not certified. | Test exact selected artifact, routing, manifest, full private-media gate and source SHA after E01/E03. Reuse unchanged source-bound checks; no redundant SEO/artwork campaign. |

## Work that can proceed without new clinic facts

The next private engineering batch can isolate accepted nonmedia Atlas/Folio/cinematic interactions from review-only image gates, prepare a migration-only operator path, test build reproducibility with sanitized fixtures, and clarify artifact/rollback contracts. It must preserve all approved behavior and must not silently make private images public. No clinic wording, hours, dates, credentials or image associations need to be invented for that work.

The owner can review the consolidated index now and provide C01–C09 inputs independently. Do not block private source preparation on unavailable photographs; do not use that absence to approve substitutes.

## Recommendation and exact next authorization

**GO for a bounded private release-path integration phase** once the owner authorizes E01/E03: separate the accepted nonmedia experience from private artwork review gates and make the migration/build boundary reviewable in a fresh fixture. Preserve the accepted design; this is not a redesign.

**NO-GO for hosted cutover or public launch.** A plain V4 flag flip does not deliver the full preferred private experience, and hosted configuration, content sign-offs, media rights and production recovery remain unresolved.

Recommended next owner instruction: “Authorize private integration of the accepted nonmedia cinematic, Atlas and Folio experience into a production-safe default-off V4 release contract, plus separation of build/migration steps from content initialization. Keep every uncleared image blocked. Use isolated fixtures only; no push, merge, hosting, account access or CMS publication.”

Read-only hosted verification, paid staging, DNS, production database access, public indexing and deployment require separate explicit authorization later. No such action is requested or performed by this package.
