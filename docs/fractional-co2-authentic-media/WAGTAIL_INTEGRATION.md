# Exact current Wagtail media contract and handoff

Inspected read-only at baseline `e468be3bc48b702da1e722170822ec37a0a92b45`. No media upload, page/snippet write, publication, feature activation or rendering change is made in this handoff.

## Verified destination and fields

- Existing local published `TreatmentPage`, page72, `/treatments/fractional-co2-laser/`, title “Fractional CO₂ Laser Treatment in Jammu”. Local fixture: `layout_mode=hybrid`, `hero_image_id=None`, seven body blocks, zero `layout_additions`. These are local-fixture observations, not a production database inspection.
- `TreatmentPage` inherits `BaseFlexiblePage.hero_image`, nullable Wagtail Image FK: [home/models.py](../../home/models.py), lines602 and887. Editor location: **Pages → Treatments → Fractional CO₂ Laser Treatment in Jammu → Page introduction and builder hero → Hero image**. This is an existing field, not a new equipment/approval model. `social_image` is separate; do not change it as a side effect. SEO may use `social_image or hero_image` in other rendering paths, so assignment needs an explicit social/metadata review too.
- Active V4 uses [home/templates/home/studio_v4/page.html](../../home/templates/home/studio_v4/page.html) and [reading.html](../../home/templates/home/studio_v4/reading.html). Its opening does **not** read `page.hero_image`. The private H1 adapter/route at [home/studio_v4_co2_artwork.py](../../home/studio_v4_co2_artwork.py) is an archived conceptual-art study, not a cleared-equipment image association. Do not replace its master, alter its historical caption or repurpose that flag as public approval.
- The older v37 imported-article template does read `page.hero_image` and uses `fill-900x1100-c100` with eager loading; this is **not** proof of V4 integration or suitable equipment framing. See [imported-article.html](../../home/templates/home/editorial_v37/imported-article.html). Avoid switching rendering modes or altering existing source HTML to force an image into the page.

## Existing editor-controlled image insertion

**Pages → exact treatment page → Exact-design additions → Image** maps to `BaseFlexiblePage.layout_additions` and `ImageSectionBlock`: [home/blocks.py](../../home/blocks.py), lines331 and951. Its real fields are `image`, `alt_text`, `caption`, optional `link`, `crop` and `layout`. `body` also supports Image blocks, but rewriting body/builder mode is unnecessary and could replace the guide.

For a future cleared-file local demonstration without runtime changes, an Image addition with **Original ratio**, factual alt/caption and a meaningful full-image link is available. However, current V4 `page.html:16` appends hybrid additions **after the page-family content**; it does not honour per-section `after_hero`/anchor placement there. Do not promise that choosing “After hero” or a clinical anchor inserts it within the V4 guide.

[home/templates/home/blocks/image_section.html](../../home/templates/home/blocks/image_section.html) uses single Wagtail `{% image %}` renditions: original=`width-1400`, portrait=`fill-800x1100-c100`, landscape=`fill-1400x800-c100`, square=`fill-900x900-c100`, lazy loading and declared dimensions. It currently supplies no explicit AVIF/WebP `srcset` or artwork-inspector wiring. Its crop/format/bytes must be assessed with actual equipment photos; it must not remove a model label, handpiece or base. Do not certify the photography budget from this existing template alone.

## Recommended future opening location, after receipt and approval

Prefer a **small CMS-bound figure after `.v4-reading-intro` and its reading/request actions in `reading.html`**, using only the exact treatment route and its selected, cleared `page.hero_image`. Retain title/introduction/clinical guide unchanged and keep phones text-first. This needs a future focused V4 binding/partial for real imagery, factual approved alt/caption, responsive Wagtail renditions and optional full-image inspection; it is **not already implemented**. No new gallery/model/library is required merely to prepare this handoff. An explanatory figure, if approved separately, should be reviewed next to the first “What is a fractional CO₂ laser?” section (`#what-is-a-fractional-co-laser`); current V4 addition placement cannot do that automatically either.

Use the native approved file as the Wagtail source, retain its external SHA-256 record, and derive encodings from it without upscaling. Future screenshots and focused bytes/LCP/CLS/accessibility/keyboard/touch/no-JS checks should occur only after a real approved asset and proposed binding exist. The current typography-led public opening remains in place meanwhile.

## Media approval is not automated

Read-only runtime inspection confirms the default `wagtailimages.Image` model (`title`, `description`, `file`, `collection`, dimensions, focal point and internal `file_hash`, among other standard fields). There are no dedicated device-verification, photographer-licence, clinical-consent or publication-approval fields. Keep those decisions in the external intake ledger and signed clinic records. Do not assume the internal `file_hash` is the required original SHA-256 without checking its algorithm; calculate the independent source SHA-256.

An admin collection/page draft is not a private media-serving gate. Do not upload uncleared equipment identity records or proposed anatomical diagrams to public Wagtail storage. Use the existing isolated local fixture/storage for future review, then obtain separate owner permission before any public upload/association/publish. Record prior image ID/revision, caption, focal point and social image before an authorised change and retain a rollback association.

## Current stop point

H1 is archived, unselected at23/30; no H2/refinement. G1/G2 remain archived and Psoriasis production closed. No real equipment photo/model verification, clinical diagram approval or new branch photo has been supplied in this task. Manufacturer/model/branch confirmation, source privacy, photographer/branding rights, Dr. Langer's caption/context or diagram review, owner selection and publication authorization all remain outstanding. Karan Nagar/Paloura's [accepted photography handoff](../cystic-acne-pilot/PHOTOGRAPHY_HANDOFF.md) is unchanged. Its baseline SHA-256 is `4fc9e8dca8cbf0e9ffa5a61a66776717a9d13d68457be8f6b7fa1b2504bf7191`.
