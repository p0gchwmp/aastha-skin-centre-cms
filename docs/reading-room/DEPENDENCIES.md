# Frontend dependency and motion usage

No dependency or lockfile changes, installations or licence additions in this batch. Existing package versions remain unchanged.

| Existing package/implementation | Actual role | Reading Room decision |
|---|---|---|
| Motion 13.4.0 | Existing shared Studio/collection scroll utilities | Preserve; no extra Motion imports in the two new controllers |
| GSAP 3.15.1 / Flip / ScrollTrigger | Existing accepted Atlas, Folio and conditional desktop cinematic choreography | Preserve conditional loading; no GSAP import for reading/menu |
| Lenis 1.3.27 | Installed experimentation dependency | No new import; native scrolling for reading |
| React / React DOM / lucide-react / OGL / Visx | Existing islands or experiments | No new import into Django reading/navigation |
| React Bits / Bencho / Open Design | Prior studies and tooling | No copied source, new library or runtime dependency |
| Browser Web Animations / native details / progress / anchors | Short menu entrance, disclosures, progress and section navigation | New first-party implementation; no third-party licence requirement |

`studio-v4-navigation.js` is a small shared V4 enhancement because the same native menu exists across V4 pages. `studio-v4-reading-room.js` is a separate dynamically imported chunk only when an eligible article renders `data-reading-room`. Reading CSS loads only for the article family. Existing generic reading/menu loops skip their new owners to prevent duplicate listeners. New controllers own abortable events, cancel animations/frames and disconnect observers on disposal; BFCache preserves/restores the appropriate native history state.

The menu entrance is 190ms, chapter motion is native smooth scrolling only when the visitor permits motion, and icon transitions respond to user state. Reduced motion and global Pause remove choreography. No pinned reading scene, scroll interception, perpetual decorative animation or mandatory reveal delays medical information.

Measured compiled/gzip sizes and before/after actual page-transfer totals appear in `bundle-sizes.json` and `performance-comparison.json` in the review ZIP. The Vite build still emits existing experimental chunks; emission does not mean those chunks are requested by a journal page. Lighthouse network evidence distinguishes emitted files from actual page transfers.
