# Studio V4 design tokens

The Studio token block in `home/static/css/studio.css` is the source of truth for the V4 implementation. `studio-v4-design.css` applies those values to components. This note records decisions. It does not create a second palette.

| Role | Token | Use |
| --- | --- | --- |
| Ground | `--v4-ground` / `--st-paper` | The normal page ground throughout V4 |
| Panel | `--v4-panel` / `--st-white` | Both branch hours panels, portrait frame, journal caption |
| Inverse | `--v4-inverse` / `--st-ink` | About and the homepage collection |
| Accent | `--st-wine` | Focus, selection and subject metadata |
| Subject fields | `--st-rose`, `--st-apricot`, `--st-sage`, `--v4-laser-field`, paper and archive tones | Original atlas, collection, exhibition and directory plates |
| Type | `--st-display` and `--st-body` | Bricolage Grotesque for display and Manrope for interface and reading |
| Archive type | `--v4-archive-face` | Georgia is scoped to the retained Dark Marks title impression |
| Line, frame and crop | `--v4-line`, `--v4-portrait` | Same 1 px square frame and 4:5 crop on the approved physician photo, capped at 298 CSS px |
| Action and reading | `--v4-touch`, `--v4-caption`, `--v4-action-radius` | 48 px standalone target, footer links at least 14 px at default text size, action pills at 40 px |
| Motion | `--st-ease`, reduced-motion query, and existing site motion control | Short feedback for selection and direction. Keep focus visible and provide an immediate static state. |

The visit-notes drawing reads the display and body font tokens after fonts are ready. Icon-only rails retain accessible names and text feedback. Standard icons for menu, phone and chat continue to communicate their conventional functions. Original domain glyphs identify the care categories and status-bearing controls.

The previous photography and premium-system specs remain historical design references. Current rendered evidence lives in the Batch 4 browser report.
