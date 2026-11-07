# Aastha Studio Cut — media rights and permitted roles

Checked 8 November 2026. This record separates ordinary copyright permission from identity, clinical-result consent and endorsement. New stock details are editorial illustrations, never Aastha premises, devices, staff, patients, results or product recommendations.

## Newly matched candidates

| Asset | Creator / primary source | Role and use | Renditions / alt text | Disposition |
|---|---|---|---|---|
| `comb-study` | [cottonbro studio](https://www.pexels.com/photo/close-up-shot-of-wooden-and-plastic-hair-combs-7428093/); [Pexels licence](https://www.pexels.com/license/) | Used: Hair guide and treatment collection | 640/1280px WebP, centre-cropped 4:5; Wooden and plastic combs in an editorial still life; not clinic equipment | Matched photo ID and downloaded source hash in `home/static/images/studio/sources.json`. No identifiable face or brand endorsement role. |
| `notebook-study` | [Taiye Salawu](https://www.pexels.com/photo/elegant-pen-on-open-notebook-with-sunlight-38041125/); [Pexels licence](https://www.pexels.com/license/) | Used: Journal and consultation preparation | 640/1280px WebP, centre-cropped 4:5; A pen and open notebook in sunlight; an illustrative still life | Matched photo ID and downloaded source hash in `home/static/images/studio/sources.json`. No identifiable face or brand endorsement role. |
| `water-study` | [MEHMET AYTEMİZ](https://www.pexels.com/photo/sunlight-reflecting-on-the-ripples-on-the-surface-of-the-water-17986769/); [Pexels licence](https://www.pexels.com/license/) | Rights-cleared candidate; not assigned to a medical topic or shipped in rendered scenes | 640/1280px WebP, centre-cropped 4:5; Sunlight across water; an illustrative editorial study | Matched photo ID and downloaded source hash in `home/static/images/studio/sources.json`. No identifiable face or brand endorsement role. |
| `skin-fold` | [Mizuno K](https://www.pexels.com/photo/close-up-of-rolls-on-mans-body-13765631/); [Pexels licence](https://www.pexels.com/license/) | Used: Navigation concern preview; cover experiment rejected | 640/1280px WebP, centre-cropped 4:5; A close detail of natural skin folds; illustrative photography, not a patient or result | Matched photo ID and downloaded source hash in `home/static/images/studio/sources.json`. No identifiable face or brand endorsement role. |
| `hair-light` | [Kate Andreeshcheva](https://www.pexels.com/photo/close-up-of-a-womans-hair-and-shoulder-9158212/); [Pexels licence](https://www.pexels.com/license/) | Used: Hair atlas and reading | 640/1280px WebP, centre-cropped 4:5; Hair in natural light; illustrative editorial photograph, not a patient or hair treatment result | Matched photo ID and downloaded source hash in `home/static/images/studio/sources.json`. No identifiable face or brand endorsement role. |
| `sun-study` | [hello aesthe](https://www.pexels.com/photo/hat-and-sunglasses-on-beach-16770399/); [Pexels licence](https://www.pexels.com/license/) | Rights-cleared candidate; not assigned to a medical topic or shipped in rendered scenes | 640/1280px WebP, centre-cropped 4:5; A sun hat and sunglasses; illustrative still life | Matched photo ID and downloaded source hash in `home/static/images/studio/sources.json`. No identifiable face or brand endorsement role. |

The ordinary Pexels licence permits website use and alterations, and restricts misleading endorsement and offensive use of identifiable people. Primary photo pages and licence were inspected; no independent model-release document is claimed. Source IDs are matched in the primary photo URL and CDN resource. Images were visually reviewed. Anonymous detail crops are labelled illustrative and make no condition or outcome claim. Water and sun-hat images remain candidates rather than forced decorative filler.

## Existing material retained

| Asset | Evidence | Permitted role |
|---|---|---|
| Approved Dr. Cheena Langer portrait | Existing Aastha approval in `home/approved_media.py`, source manifests and public Wagtail Doctor.photo. Source approximately 596×900. | Genuine physician identity only. Natural responsive rendition; no generated detail, filter, face replacement or upscaling. |
| Skin hand/daylight/texture | Angela Roma; Pexels 7479583 / 7479630 / 7479530; prior flagship source manifests | Illustrative natural skin details, explicitly not patients or outcomes. |
| Hair texture | Eva Bronzini; [Pexels 7599716](https://www.pexels.com/photo/close-up-of-dark-curly-hair-7599716/) | Illustrative hair texture, not restoration proof. |
| Cotton detail | Tara Winstead; Pexels 6690193, prior source manifest | Editorial object detail, not clinical equipment. |
| Existing clinical-result gallery | Existing approved source records and generated local renditions only | Unchanged clinical gallery on original treatment routes. No new image, consent or claim. Source data digest verified separately; patient/result images excluded from review ZIP. |

## Original graphic assets and typography

- Twelve original 24px open-stroke symbols in `home/templates/home/studio/symbols.html`: arrow, plus, menu, close, pin, book, calendar, check, search, pause, phone, chat. No Iconly or other commercial icon asset copied.
- Care-stage linework in `home/templates/home/studio/homepage.html` depicts the existing five care stages; changing node and label are functional reading feedback. It is not a medical/anatomical model.
- Branch geometry in `home/templates/home/studio/branches.html` connects the two named branches as a directory illustration, not a geographic map or travel-distance claim.
- Marquee mark is original eight-stroke geometry, not a brand emblem or decorative status.
- Manrope remains self-hosted under its existing licence. New Bricolage Grotesque is sourced from Google Fonts, variable Latin TTF (compressed by local static delivery), with `home/static/fonts/bricolage-grotesque-OFL.txt`. Google Fonts request/source CSS is retained in development evidence. No paid font or third-party brand face copied.

## Owner photography / object gaps

No approved environmental portrait, current branch exterior/interior/entrance series, genuine device still-life or educational GLB was supplied. The absence is not filled with stock premises or invented equipment. Most valuable shoot: landscape and vertical Dr. Langer portrait in the actual practice, both branch wayfinding/interior sets, a clear reception/entrance view, and non-patient real-device detail. Provide written creator permission and consent; exclude records/screens and identifiable patients. A clinic-device 3D viewer remains blocked on an authentic, approved object model.


## Final composition use

The cover uses the retained skin-hand detail and genuine Wagtail physician portrait. The new skin-fold candidate is used only as the navigation concern preview, not as the selected hero. Comb, notebook and hair-light stills serve distinct collection, journal and hair-guide roles. Water and sun-hat candidates are not rendered. Journal list entries alternate photographs with original question/open-book SVG plates in `home/templates/home/studio/journal.html`; these are editorial topic symbols rather than condition or result illustrations. Published clinical-source records and gallery imagery remain unchanged. Exported full-page screenshots cover only the clinical-result image viewport with a neutral privacy mask; this mask is absent from the functioning website.
