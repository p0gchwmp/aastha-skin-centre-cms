# Care Atlas — one-component recovery checkpoint

Base Codex checkpoint: `8c376e47372062e82156598cfe27155d6860890d`. Audited Cursor checkpoint: `2e56ba2413d23d417b545e7d22fa3cf8a33506b3`. Work remains on `codex/aastha-v4-completion`; both worktrees and all earlier evidence are preserved.

## Delivered scope

The homepage's six-specialty Care Atlas is reimplemented using current Wagtail concern groups and the existing Batch 5 artwork. The directory spine experiment is audited separately and is not installed. No Cursor file is imported. The collection, exhibition, physician, clinics, directory mappings, booking controller and published medical content retain the Batch 5 implementation.

Each specialty has a deliberately different editorial spread: image/text exchange sides, column proportions change, the hair/aesthetic typography grows and the reading alignment changes. Palette and substantial imagery follow the selected specialty. The optical study retains its complete silhouette and floor caustic on phones. At 320 pixels, redundant leading symbols are omitted from the selector so labels and the trailing arrow remain distinct.

`frontend/src/studio-v4-atlas.js` is the sole enhanced selection owner. It correlates actual figure and reading elements through matching Flip IDs, captures rendered geometry and animates transform/scale with GSAP Flip for 280 ms using `power3.out`. It does not animate layout dimensions frame by frame or introduce an extra scroll region. A rapid subsequent selection kills the former timeline before capturing its current geometry. Keyboard selection, global Pause and reduced motion apply the current state immediately. Focusing a clinical link also settles the spread.

The older native Atlas selector and the V4 leaf-turn scroll observer are excluded before they register on the new private boundary. Other accepted site interactions remain intact. A WeakMap prevents duplicate mount ownership. `atlas.careAtlasController` is an integration/test handle exposing `destroy()` and a snapshot of the actual owned GSAP state; it is not a new product control.

Destroy aborts nine component event registrations, disconnects both platform observers, kills owned timelines/tweens, removes temporary Flip IDs/styles and restores six static panels. BFCache pagehide/pageshow settle the current state. Resize settles an in-flight transition. Image decode and module-loading continuations check disposal/revision tokens before writing. The controller and Flip engine have separate loading boundaries: the native module loads only where this Atlas exists; GSAP/Flip load near its viewport or on pointer intent while motion is permitted. Booking loads neither Atlas nor Flip.

## Private preview

Use `tools.studio_v4_atlas_settings` for a loopback preview. It extends the Batch 5 production-like private settings and sets only `STUDIO_V4_ATLAS_REVIEW=True`. The template flag requires the Batch 5 host/art boundary and the homepage path. The flag is absent from production defaults. Query parameters cannot enable it.

Build frontend assets, run `build_release_styles()` from `tools.build_studio_v4_renditions`, collect static assets and start the local server with the private settings. The dedicated bundled stylesheet avoids an extra blocking request. The existing candidate artwork remains outside public static/media paths. No CMS revision or source body is rewritten.

## Evidence and limitations

`tools/verify_studio_v4_atlas.cjs` captures all six states at 1440, 768, 390 and 320 pixels, including full component frames. Its mouse recording samples real rendered figure positions during Flip, then exercises rapid changes, global Pause, keyboard selection, stable guide focus and live reduced-motion changes. Its touch recording shows multiple actual selections, a real clinical destination and browser Back. Console/network observations and layout-shift entries are exported with the report.

Lifecycle evidence uses Chrome's actual event-listener inspection and wrapped native observer methods. Three destroy/remount rounds check that delegated events disappear, both observers disconnect, no owned tween survives and a duplicate mount returns the same controller. These checks supplement the rendered recordings; they do not replace visual judgment.

The first browser pass exposed two visual defects, now independently rechecked: the 320 selector spacing and mobile optical crop. The initial immediate post-emulation reduced-motion assertion ran before the browser dispatched its media-query change. The corrected check waits for actual tween disposal, and the stylesheet suppresses movement immediately on that preference. The failed diagnostic and the corrected recordings remain separate. No incomplete recording is presented as final evidence.

Final checkpoint validation, performance reports and source hashes are recorded in `audit-artifacts/cursor-recovery-atlas/verification.json`. The static `review.html` includes playable mouse/touch films, four-width before/after comparisons, six states, classification audit, exact patch and technical reports. Initial diagnostics remain available but are not counted as passing results.

## Human review gate

The [independent review](INDEPENDENT_REVIEW.md) supports advancing the corrected Atlas to the human Creative Director. This is not creative approval. The tactile folio is **not implemented or integrated** in this checkpoint. It stays deferred until the owner approves this Atlas in live review.

All six generated images remain private candidates with their earlier rights and clinical-context decisions pending. The first cream perforated ceramic stays excluded. P01, P03, the three P02 studies, Derma Dew and clinical-result media retain their independent holds. The P02 typographic cover, consultation policy, source clinical-review warnings and nineteen local-only noindex areas are unchanged.

No push, Render provisioning, staging, production deployment or production CMS change is part of this work.
