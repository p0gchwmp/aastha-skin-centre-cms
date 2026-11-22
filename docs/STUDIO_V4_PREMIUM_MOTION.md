# Studio V4 premium motion private review

The worktree branches from accepted release checkpoint `0e8640b7e1a7a4ef34fb619565a986c946e05af2`. The review runs against the real Django templates and a scratch copy of the existing sanitized Wagtail fixture. Private motion is enabled only by the review launcher and on loopback hostnames. The normal release and legacy renderer keep their existing activation controls.

## Family coverage

| Family | Implemented for this review | Existing behavior used |
| --- | --- | --- |
| Homepage collection | Perspective, folded-sheet depth and shorter scroll travel. Optional desktop smooth scrolling, initially off. | Existing ScrollTrigger collection, six direct treatment links, motion pause and mobile layout. |
| Homepage exhibition | Framed textile panorama with directional movement, changing scale and a scroll-linked rule. | Existing private artwork gate, static and swipeable alternatives, full artwork link. |
| Treatments | Six spatial arrangements with a moving preview, altered plate proportions and a wider category index. GSAP Flip changes position and scale between desktop arrangements. | 52 guide destinations, displayed search/filter status, mobile filter and browser history. |
| Concerns | Ruled category spines and original named Aastha symbols. Heading reveal follows category changes, with a native compact control on phones and tablets. | 53 labels, searchable mappings, native guide links. |
| Treatment guides | Release-speed adjustment and lighting across the existing paper fold. The optional light-angle study has a CSS swatch, labelled slider and a drag handle. | Folio jacket, consultation information, mobile sheet, article links and pause. |
| Physician | Mounted authentic portrait, brief display-title reveal and a chapter indication that follows reading position. | Wagtail physician record, clinical focus, consultation hours and branch details. |
| Journal | Optional directional article sampler reads titles, introductions and links already rendered by Wagtail. Chapter changes animate the compass label. The featured plate preloads on desktop, and mobile prioritizes the text that precedes it. | Ten published articles, article index, native links, compass and progress semantics. |
| Menus, breadcrumbs, utility, clinic, booking, search, footer, 404 | Shared link icon states, visible focus and reception wayfinding cues. | Accepted navigation, clinic comparison, search and recovery, address copy, related reading and consent. |

## Dependency and design provenance

| Name | Locked version or source | Use |
| --- | --- | --- |
| GSAP | 3.15.1 · Standard no-charge licence | Existing ScrollTrigger drives the collection. Flip reflows the Treatments spread. Draggable is loaded when the optional light-angle study opens. |
| Lenis | 1.3.27 · MIT | Existing `editorial-scroll.js` uses one GSAP ticker for ScrollTrigger updates. Explicit desktop opt-in only. Preview pause, reduced motion and visibility release it. |
| OGL | 1.0.11 · Unlicense | Original small fragment shader for light on linen. Loaded on fine-pointer desktops after opening the study. Draws on changes and resizes, with no permanent render loop. |
| Motion | 13.4.0 · MIT | Mini module loaded on first enhanced heading or chapter transition. The journal sampler uses the existing React Motion integration. |
| React / React DOM | 19.2.0 · MIT | One island, imported when the Journal sampler opens. All article routes and links are still native. |
| Vite | 8.3.6 · MIT | Adds a review entry and leaves the dependency lock unchanged. |
| Bencho | Card Stack and licensing page | Behavioral reference for stacked, readable overlapping sheets. Original implementation uses the repository's earlier choreography, artwork and controller. |
| React Bits | Stepper and repository licence | Directional stepping pattern adapted from the repository's existing visit-stepper study to actual Wagtail stories. Original JSX, no copied third-party source or assets. |

Upstream references: [GSAP licence](https://gsap.com/standard-license/), [Lenis](https://github.com/darkroomengineering/lenis), [OGL](https://github.com/oframe/ogl), [Motion](https://github.com/motiondivision/motion), [React](https://github.com/facebook/react), [Vite](https://github.com/vitejs/vite), [Bencho About and licence](https://bencho.dev/about), [Bencho Card Stack](https://bencho.dev/blocks/card-stack), [React Bits Stepper](https://reactbits.dev/components/stepper), [React Bits licence](https://github.com/DavidHDev/react-bits/blob/main/LICENSE.md).

## Rendered critique

The textile panorama and the folio are the strongest expressions of one material system. The panorama retains the private artwork as its focal point and its frame provides visual separation from the guide index. The shorter collection keeps the six destinations in reach. The directory is more useful when the art and guide preview change spatial roles. Pigmentation uses an image-led horizontal spread with the guide copy centred in its own column. Concerns stays more compact and text-led, especially on phones.

The physician mount makes the authentic portrait feel like an editorial plate, though the size of the supplied headshot limits the composition. The journal sampler makes browsing useful for readers who want to inspect a single introduction. It remains optional because sequential exploration would be slower as the only index. The paper study is best understood as a private motion detail. Its accessible range control and CSS sample retain the idea when WebGL is unavailable. Authentic branch photography, device imagery and further editorial artwork remain subject to the previously recorded approvals.

## Reopen the preview

From the isolated worktree, run `npm --prefix frontend ci` and `npm --prefix frontend run build`. Use the project's Python environment and run:

```powershell
python tools/run_studio_v4_premium_review.py --accepted C:/Projects/aastha-studio-v4-completion --port 9041 --artwork --derma-dew
```

For comparison, use `--baseline` from the accepted checkout on port 9040, pointing to the launcher in the review checkout and using the same artwork flags. Start the review checkout on port 9042 without the artwork or Derma Dew flags for media-hold checks. Run with `--legacy` on port 9043 for renderer rollback. The launcher uses the accepted local review database, media and static artifact paths listed in its source. The review ZIP contains evidence and the patch. The Wagtail fixture and original artwork are dependencies kept in the accepted worktree.

The browser harness needs the project's existing Playwright and axe-core tooling and Chrome. Pass an output directory to `tools/verify_studio_v4_premium.cjs`. The route script compares HTTP results to the accepted hosted-preflight route inventory. Lighthouse reports capture emulated mobile navigation using Chrome. No physical handset, native browser zoom or screen-reader certification is inferred from these checks.
