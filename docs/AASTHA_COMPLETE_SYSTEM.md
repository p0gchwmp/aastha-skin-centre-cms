# Aastha complete experience: component and content guide

The approved Signature Edition is the foundation. This system extends the
production Django/Wagtail renderer on an explicit, loopback-only workbench.
No migrations, frontend framework or new animation dependency were introduced.

## Tokens and type

| Role | Existing token / value |
|---|---|
| Paper | `--fl-paper` #f6f0e8 |
| Ink | `--fl-ink` #30262a |
| Wine / paired ink | `--fl-wine` #762844 / `--fl-light` #fffaf2 |
| Deep colophon | `--fl-deep` #4d1830 |
| Petal / surface | `--fl-petal` #ead3d8 / `--fl-surface` #e9e0d7 |
| Functional type | Manrope400–800, existing local variable font |
| Editorial display | Cormorant Garamond400–600, existing local font |
| Layout | Existing1440px maximum, responsive24–72px gutters;70ch reading measure |
| Space | Existing8/16/24/32/48/64/96/144px scale |

Shared colour/font tokens remain in `editorial-flagship.css`; complete styles
are scoped to `.ce`/unique `ce-*` components. Historical variants receive no
complete stylesheet. The existing display font is recorded as an intentional,
file-scoped Impeccable detector exception: root DESIGN.md describes historical
V5 rather than the owner-approved flagship pair. No accessibility gate is waived.

## Components and responsibilities

- **Header:** native disclosure, live published concern destinations, clear main
  routes, active states; natural keyboard order, Escape and outside close.
- **Footer:** settings-backed phones/WhatsApp/email, live branch addresses,
  site/policy navigation and creator credits. Mobile action bar keeps the request
  wording. No invented ratings, affiliations, prices or experience counters.
- **Actions:** wine with light paired text, restrained cut corner; underlined
  editorial links. Instant3px focus ring, touch-sized controls and no icon-only
  essential route. Search/forms use native labelled fields and high-contrast edges.
- **Breadcrumbs:** actual ancestor URLs; readable index labels replace historical
  fixture placeholders in presentation. Persisted SEO titles are preserved.
- **Reading:** native table of contents, responsive70ch prose, real headings,
  lists, references, FAQ/deep-dive disclosures and route-specific related links.
- **Catalogue:** published ExactPageLayout groupings reconciled with every live
  treatment; new published entries appear without template edits. Search enhances
  the complete native list. Concern links bring the selected published group first.
- **Doctor:** genuine published portrait, confirmed MD, editable short bio,
  interests and optional biography. Old imported hybrid body with unsupported CV
  claims is excluded; new editor additions and full builder mode remain available.
- **Treatment:** existing exact clinical article, source links, FAQ and approved
  route-specific clinical gallery; optional published hero, otherwise labelled
  licensed natural detail. No invented treatment efficacy or suitability copy.
- **Journal:** real published articles, actual author/reviewer relation only,
  comfortable reading. Seed dates do not establish history and are not displayed.
- **Locations:** actual names/addresses/maps; owner-confirmed slots and same-day
  confirmation. No stock image masquerades as a branch; actual CMS branch photo
  appears when supplied. Stored old seed schedules await approved content updates.
- **Consultation:** one shared original form fragment and the existing v2
  controller; validation, consent, reviewable WhatsApp request. No automatic booking
  or external submission in QA. No-JS users have call/WhatsApp links; form stays
  hidden unless its controller initialized, preventing personal details in GET URLs.
- **Utilities:** quiet policies and search, useful404, honest request-status page,
  existing area routes pointing to the two actual Jammu clinics.

## CMS and SEO boundary

`BaseFlexiblePage.get_template` selects the complete family only when local
settings, loopback host and flag1 all allow it. Production remains unchanged.
Published ExactPageLayout is read, never rewritten. Its article paragraphs are
retained while obsolete chrome/sidebars/duplicate H1 are removed. The one known
old MBBS qualification string is normalized to the owner's confirmed MD in this
view. Hybrid additions and full builder mode remain editable. Userbar/revisions,
public URLs, canonical override and robots/sitemap behavior remain in Wagtail.

The complete local JSON-LD retains entities, URLs, relationships and breadcrumbs,
normalizes the confirmed physician qualification, and omits unverified seed
prices, weekday schedules, awards/ratings and publication dates. The production
schema generator and database SEO values are unchanged. Search excludes private
pages as well as unpublished or internal-search-hidden pages.

The homepage keeps existing Motion13.4 choreography. Inner pages load a small
native module only. Reduced-motion and no-JavaScript content are first-class;
there is no smooth-scroll override, new3D stack or speculative dependency.

## Review boundaries

This is a complete **local design review**, not production promotion. Public
publication history, medical sign-off, a fuller CV, new genuine portrait and
actual branch/equipment photographs still require owner input. Field INP is
unavailable. Lab timing is never labelled as verified field INP. Exact SHAs and
measured results live in generated review JSON and the test logs.
