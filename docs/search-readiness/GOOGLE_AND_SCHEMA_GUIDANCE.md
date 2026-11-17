# Official guidance reviewed — 18 November 2026

Sources were read during implementation. The following are narrow paraphrases of the points applied; none guarantees eligibility, indexing or ranking.

- [Google: AI features and your website](https://developers.google.com/search/docs/appearance/ai-features): existing SEO fundamentals apply; no special AI files or schema are required. Support visible textual content, real links and structured data consistent with the page.
- [Google: Article](https://developers.google.com/search/docs/appearance/structured-data/article): identify human authors as Person, provide their identifying profile URL, and use accurate applicable dates. Recommended fields are not permission to fabricate them.
- [Google: ProfilePage](https://developers.google.com/search/docs/appearance/structured-data/profile-page): identify the actual profile subject and maintain consistent references from authored articles.
- [Google: general structured-data policies](https://developers.google.com/search/docs/appearance/structured-data/sd-policies): markup should represent the visible content accurately. Syntactic validity alone does not establish eligibility or guarantee display.
- [Google: LocalBusiness](https://developers.google.com/search/docs/appearance/structured-data/local-business): describe genuine business identity/address and only accurate applicable details. Existing MedicalClinic entities and verification gates are preserved.
- [Google: BreadcrumbList](https://developers.google.com/search/docs/appearance/structured-data/breadcrumb): use a meaningful user path and ordered named items. Existing trails already meet the checked structure and were not padded with extra nodes.
- [Google: canonical URLs](https://developers.google.com/search/docs/crawling-indexing/consolidate-duplicate-urls): keep canonical signals consistent; canonical annotations and sitemap membership have different strengths. Query variants are not automatically new content pages.
- [Google: sitemaps](https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap): list intended canonical, fully qualified URLs. The noindex confirmation and held areas remain omitted.
- [Google: robots meta/header controls](https://developers.google.com/search/docs/crawling-indexing/robots-meta-tag): crawl access and indexing directives are different controls. A robots file is not an authentication boundary, and noindex cannot be read if crawling is denied.
- [Google: snippets](https://developers.google.com/search/docs/appearance/snippet): descriptions should be useful and page-specific; Google may choose a different snippet. Existing unique CMS descriptions remain the source, with no arbitrary character-count rewrite.
- [Schema.org: Physician](https://schema.org/Physician): the type includes medical-organization semantics. The existing entity retains Physician while gaining Person for its factual role as an individual author/profile subject, with one stable identity.
- [Schema.org: medicalSpecialty](https://schema.org/medicalSpecialty) and [Dermatology](https://schema.org/Dermatology): the property expects a MedicalSpecialty value; Dermatology is the current enumeration member. The older Dermatologic term is superseded. The code uses the current URI for the same existing specialty.

No private source, fixture database or unpublished content was uploaded to Google validation services. Validation evidence in this package is explicitly local.
