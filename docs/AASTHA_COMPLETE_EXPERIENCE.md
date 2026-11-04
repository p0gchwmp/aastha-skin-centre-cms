# Complete experience — active development record

Foundation: Signature Edition `0c19df752cda40d463f98f0683501e98e1662d3b`.
Branch: `codex/aastha-complete-experience`. All work is local. No public promotion,
database rewrite, hosting change or deployment is authorized.

## Homepage audit and decisions

- Retain the wine/ivory identity, genuine physician, all chapters and descending
  folio. Refine the mounted-photograph look into a varied editorial collection.
- Replace the limited anchor header with a shared, native-disclosure navigation
  system linking concerns, catalogue, doctor, journal, branches and reception.
- Quarantine the bottle/spa still life, beach sunscreen and scalp-dropper images
  from clinical/procedural roles in this edition. They are licensed illustrations,
  not evidence of laser care, restoration or Aastha equipment. Their previous
  placements remain preserved in the Signature Edition comparison.
- Use non-identifying natural skin/hair details only as explicitly illustrative
  media; use typography when no appropriate genuine clinical image exists.
- Keep complete published guide destinations and use actual CMS introductions
  rather than add new efficacy, recovery or suitability claims.
- Give scope of care an expandable category index, journal real CMS topic and
  author/reviewer metadata only when supplied, and clinics practical navigation.
- Consolidate header/footer, action hierarchy, breadcrumbs, captions, disclosure
  and reading patterns into small Django includes, not a new frontend framework.

## Performance audit before further media

The supplied Lighthouse identifies `h1#fl-title` as LCP. Its critical chain
includes both existing stylesheets and the Cormorant font. HTML transfer is
about53KB without compression; Manrope is already preloaded. Initial browser
resources include two below-fold atlas photographs and the second font. The
dedicated complete review server compresses HTML for both compared variants;
it does not change production middleware. Early CSS suppresses unselected atlas
panels only when JS is available, and below-fold illustrations have low fetch
priority. No new motion framework or speculative dependency is needed.

## Medical/content safeguards

The legacy doctor template hardcodes experience, academic activity and fees.
Those strings alone do not establish owner-confirmed credentials or public
pricing. The new profile will show the confirmed MD qualification, actual linked
Doctor record and its published biography, with no fabricated achievements.
The local fixture has no full biography or branch photographs. Preserve medical
copy from editable published content; do not rewrite its meaning for layout.

## Sequence and evidence

Homepage refinement → real browser/independent review → local checkpoint →
published-model/route inventory → doctor → treatments → catalogue → journal →
locations → contact/booking/about → utilities → full journeys and site QA.
Inner-page rendering is separately whitelisted in isolated local settings so
families can be reviewed incrementally. Existing previews remain selectable.

The final records will live in `audit-artifacts/homepage-master-review/` and
`audit-artifacts/complete-website-review/`; generated JSON owns exact SHA and
measured results. This note does not claim tests or creative approval in advance.
