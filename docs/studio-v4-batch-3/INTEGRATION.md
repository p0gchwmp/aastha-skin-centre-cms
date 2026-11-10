# Studio V4 enhancement interfaces

Batch 3 keeps Django as the renderer and the published Wagtail page as the authority. The HTML contract is versioned separately from the presentation. No Cursor module is installed.

| Interface | CMS data and native contract | Integration boundary |
| --- | --- | --- |
| `care-atlas-v1` | `scenes/atlas.html` receives `content.concerns` from `studio_content`. Each item has a stable concern key, label, editorial introduction and live Wagtail pages. The selection anchors have `data-atlas-choice` and `aria-controls`. Each panel has a matching ID and real `pageurl` links. | Mount on `[data-v4-interface="care-atlas-v1"]` after the server-rendered scene is visible. Take selection from the matching key. Keep URL fragments, keyboard focus and the native link destinations. A replacement must take over selection atomically from the existing controller. |
| `treatment-folio-v1` | `scenes/folio.html` iterates `content.folios`. Each sheet has `data-folio-sheet`, a key and a live treatment permalink. | Enhance presentation around the existing sheet links. Native scrolling, buttons and links remain available for touch and keyboard. Keep vertical scrolling and open-in-new-tab intact. |
| `visit-notes-v1` | `reading.html` uses the published article heading and anchor pairs from `complete_article.toc`. `#visit-reading-points` is native `details`, and its checkboxes hold heading labels. | A replacement may enhance the disclosure. Reuse the text and selected state from the existing DOM. Keep selection local to this page and update copied status only on success. Do not feed reading points into appointment fields. |
| Original icon controls | `icon.html` and `icon-symbols.html` own the glyphs. Use DOM state such as `data-copied`, `data-ready` and native focus. Visible labels and status text carry the state independently of the glyph. | New glyphs use a 24 by 24 viewBox and 1.65 stroke. Keep focus styles and a 48 px standalone target. Respect reduced motion and forced colours. |
| Journal, search and utility | `journal.html` iterates live public `BlogPage` objects. `search.html` uses current Django results, pagination and robots behavior. The 404 form uses the same native GET endpoint. | Filter only what the server renders. Preserve article permalinks, author names, page status and crawl metadata. |

## Review and activation

1. Land a prototype only after the owner approves its actual pixels, behavior and asset rights. Port the approved presentation against these interfaces. Keep imported code and assets in a separate review commit.
2. Preview an approved candidate through the existing local V4 review boundary in `home/complete_preview.py`. Add a separate component-specific setting defaulting to false. Require local V4 review and require `STUDIO_V4_RELEASE` to be false at the mount point. A query alone must never expose an asset or change a release render. Add a release-host negative test for each candidate.
3. Use a route-scoped dynamic import after the component is in view or intentionally engaged. If the module fails or motion is reduced, retain all semantic content, link destinations and useful static states. The enhancement must clean up event handlers, media listeners and observers on teardown. Avoid two controllers owning the same DOM state.
4. Keep authored media in Wagtail with responsive renditions and explicit rights. Review-only assets live outside static/media, under the local evidence package or the existing gated review path. Provide a named source, caption, alt decision, dimensions and aspect ratio. Serve the hero without waiting for JavaScript.
5. Test all page widths, no JavaScript, keyboard, touch, reduced motion, error states and fallback. Record the same journey on Batch 2 and the candidate. Record rights and the final release decision in the register.

The reference demo remains external to the CMS. Its generic links, mock content and CSS are excluded from this branch.
