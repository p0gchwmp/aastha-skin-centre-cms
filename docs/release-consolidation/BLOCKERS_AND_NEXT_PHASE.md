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
| E01 | Resolved locally at `10dcebad57bcbd0e00e0cdb3430f2963af6e3652`. | Independent review-only media permissions are in place. Temporary typographic plates are accepted for engineering review. Final creative and media approval remains under C07–C09. [Release path](RELEASE_PATH.md) |
| E02 | Blocked by Render reauthentication. | Reconnect the existing integration for read-only inspection of effective services, configuration, health and usage. [Hosted preflight](HOSTED_PREFLIGHT.md) |
| E03 | Resolved locally at `10dcebad57bcbd0e00e0cdb3430f2963af6e3652`. | Clean source-attested build and guarded local PostgreSQL workflow verified. Hosted build and startup commands need confirmation under E02. |
| E04 | Production paired DB and media recovery not demonstrated. | Confirm account features and clinic operator controls. Obtain the separately scoped capture and isolated restore authorization. [Recovery prerequisites](RECOVERY_AND_STAGING.md) |
| E05 | Hosted nonpublic staging has not been authorized or performed for this candidate. | Inventory and prefer the existing stage if adequate. Require separate approval for a named SHA, access-controlled target, isolated fixture, build count and any incremental spend. [Staging prerequisites](RECOVERY_AND_STAGING.md) |
| E06 | Exact local artifact and performance verified at `10dcebad57bcbd0e00e0cdb3430f2963af6e3652`. | The route follow-up reuses that static artifact and verifies the changed server source. Hosted certification remains open. |
| Held areas | Fresh public checks returned HTTP 404 for all 19 URLs. The release guard reproduces 404 and noindex in both renderer modes. | Named paths only. Sitemap and search stay clear, and local review and Wagtail records remain available. [Route contract](HOSTED_PREFLIGHT.md) |

## Next owner decision

Restore read-only Render access to finish E02. Once the actual services and operator permissions are known, complete the exact E04 authorization in the recovery prerequisites. Keep protected staging as a separate subsequent decision. Public activation requires closing the hosted, recovery, owner, medical and rights gates.

The earlier integration recommendation is preserved in the Git history at `1394f14327c9973c616ff1276a93abaf0b7822a1` alongside the historical local rehearsal evidence.
