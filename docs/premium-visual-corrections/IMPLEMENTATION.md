# Targeted correction of the three private visual pilots

Parent checkpoint: `458c9c65c4e820068ea9c926eda43d607776141a`. Branch: `codex/aastha-v4-completion`. The owner marked **all three pilots REVISE**. This correction preserves the original artwork, accepted Atlas/Folio and cinematic collection. It does not grant artwork, clinical or public-release approval.

## A — artwork and guide index have separate meanings

The panorama now comes before the active guide status. Its source caption remains conceptual textile artwork. The “Published guide index” status, progress and previous/next controls sit immediately above the five-guide rail, rather than above the artwork. One set of the existing rail controls remains; the original controller and published destinations still own it.

The original PNG and its renditions are unchanged. A nondestructive viewport crop retains the central sculptural pleat and textile sweep, with less emphasis on the extreme right-hand fibre ends. The complete original frame remains available through its ordinary link and native phone pan. No repaint or new image generation was used to solve the structural ambiguity.

Desktop/tablet motion now translates the panorama horizontally over its real image overflow, rather than a barely visible 3% clip and small scale change. Normal scrolling drives it without pinning or scroll interception. An entry observer refreshes geometry after the accepted preceding collection has established its layout. Resize, Pause, reduced motion, page teardown and native phone/keyboard panning remain supported.

## B — category selection owns the artwork

`CATEGORY_THEMES` in `home/studio_v4_visual_pilots.py` maps the identifiers of published Wagtail sections. Template attributes supply that map and private study metadata to the existing directory controller. Unknown future sections keep the complete collage; they do not inherit a clinical meaning from their first guide.

| Treatment section | Artwork state | Intent |
| --- | --- | --- |
| Medical dermatology | Medical / folded fabric | This category contains acne, but its first guide no longer determines its artwork. |
| Acne scars and resurfacing | Acne / ceramic relief | Deliberately distinct wine-ground oval composition. |
| Pigmentation and laser treatments | Laser / glass plane, with pigment-paper companion | Both parts of the published combined category are represented. Laser is directly reachable. |
| Hair and scalp treatments | Hair / thread field | Tall composition with a narrow collage margin and vertical caption. |
| Aesthetic and anti-ageing | Aesthetic / folded ribbon | Plum ground and rounded composition. |
| Minor procedures and dermato-surgery | Medical / folded fabric | Intentionally shares the broader medical material; no invented specialty is inferred. |
| More published guides | Complete collection collage | Broad remainder, not a fabricated medical category. |

The six existing concern-shortcut identifiers (including the physician page’s query links) are explicitly mapped too; each selects only its existing published source guides. The eight Patient Concerns categories have explicit themes too, including their intentional shared medical groupings; their opening does not show the treatment collage. The complete mapping audit tests every rendered category and both All states, including pointer, keyboard and touch selection.

Category art and individual-guide previews have separate state. A category event supplies `category`, `key`, `label`, study and optional companion metadata. Hover/focus may preview another **published guide within that selected group**, but cannot replace the category artwork. A deliberate category choice disarms hover until actual mouse movement; layout-induced pointer entry cannot steal the selected lead. Hover preview remains available when moving into its reading link. Scrolling or crossing the directory boundary cannot retarget that link; only another deliberate category/search/guide-hover/focus choice replaces it. Keyboard focus remains explicit user intent. Source search, native categories, history hashes and real hrefs retain their existing owner.

The original collage is retained as the treatment collection overview and as material in the selected compositions. Distinction comes from different bitmap subjects, proportions, apertures, palette and typography, not six overlapping 1.85× zooms. The selected compositions reuse **existing private Batch 5 studies**; no new artworks, libraries, clinical imagery or patient/device/interior fabrications were produced. Their existing rights holds continue. The preview and source-link backgrounds now use the actual `--st-paper` design token instead of exposing the inherited rose sheet.

## Patient Concerns is a different family

The concern opening uses the genuine approved Wagtail physician portrait, the existing introduction and a broad, two-column source index on desktop. There is no collage preview or art controller on that route. Phone search sits beside a small genuine portrait, followed by the actual concern categories and guides. Treatment artwork is an optional native disclosure on phones, so a tall poster no longer precedes the first guide. All 53 concern labels and 52 treatment destinations retain their source order and hrefs.

## C — unchanged medical bitmap, improved reading frame

The existing generated bitmap remains private behind its separate medical-art setting. It is **not anatomically approved**. No replacement has been generated, and no corrected anatomical specification has been inferred.

At tablet widths the caption stacks into one column, including its clinical hold. The old cropped 1.32× inspection is replaced by a native full-illustration dialog: the entire drawing fits within the viewport using `object-fit: contain`. Mouse, touch, keyboard, Escape, focus return and reduced motion work through one artwork owner. No-JavaScript access retains the complete cover image, ordinary full-image link and unchanged published article. The dialog is optional; it hides no clinical copy.

## Verification and remaining decisions

The correction package binds the exact new local checkpoint to before/after at 1440, 768, 390 and 320, actual motion films, category mapping and stationary-pointer evidence, source/SEO/schema parity, accessibility, reduced-motion/no-JS, regressions and performance measurements. The earlier `458c9c6` evidence and originals remain preserved in their original folders and portable archive.

The attached owner correction assignment was read in full and preserved as `OWNER_CORRECTIONS.txt`. A separate full independent-review document was referenced but was not present in the attachment folder; its path was requested while implementation continued against the specific supplied findings. The new independent critique must distinguish that input from its own source and browser observations.

All three corrected pilots await Creative Director judgment. Dr. Cheena Langer must resolve the five questions in the rights/clinical ledger before a replacement medical illustration specification or publication can be approved. P01/P03/P02 studies, Derma Dew, clinical-result media, the P02 typographic cover and nineteen noindex local area routes retain their separate dispositions. No push, merge, Render, staging, deployment or production CMS change is part of this correction.
