# Aastha 2.0 — next session restart plan

## Active handoff — 4 November 2026 Signature Edition

Continue `codex/aastha-flagship-enrichment`; preserve the approved foundation
`7f1d4e4`. Start the isolated review server with
`.venv/Scripts/python.exe tools/serve_flagship_review.py --port 8013`, then open
`http://127.0.0.1:8013/?prototype=flagship-rich`. Compare `?prototype=flagship`.
Read `docs/AASTHA_FLAGSHIP_ENRICHMENT.md` and the review folder's actual
`git-checkpoint.json`/`technical-results.json` before making claims. Owner review
is the next gate. The existing public fixture has neither branch photograph nor
a full physician biography; the documented commissioned shoot/CV remain inputs.
No push, deploy, data or hosting changes. Earlier milestones below are history.

## Current handoff — 1 November 2026 flagship

Continue `codex/aastha-flagship-homepage`; do not restart or replace this homepage.
The owner's latest flagship/resume instructions supersede the historical two-screen
gates below. All ten chapters exist locally. Preserve V5.1 `a67ae55` and V5 `00d9d88`.
Read `docs/AASTHA_FLAGSHIP_REVIEW.md` for restart commands, evidence and remaining
production inputs. Read the review's `git-checkpoint.json` for the actual commit,
and `technical-verification.json` for exact-SHA outcomes; these generated records
avoid recording a guessed self-referential commit in this document.

Preview: `http://127.0.0.1:8011/?prototype=flagship`. Review gallery:
`http://127.0.0.1:8012/`. Portable review: `audit-artifacts/flagship-review.zip`.
Owner approval is next. Do not push, deploy, change hosting, change indexing,
touch production data or promote this prototype. Genuine clinic photography and
fuller approved doctor background remain the main missing production inputs.

Historical restart notes follow.

**Prepared:** 30 October 2026
**Branch:** `antigravity/aastha-art-direction-v4`
**Current milestone:** Art-Direction Overhaul V4 (`?prototype=art-direction-v4` + `&type=A|B|C`) alongside Preserved Interactive V3 (`?prototype=interactive-v3`) and Preserved *Living Skin Editorial* (`?prototype=living-skin`)
**Previous checkpoints:** `2e71fcd` (Interactive V3), `8df898a` (pre-V3 checkpoint), `7fbbbf9` (*The Living Skin Editorial* on `antigravity/living-skin-editorial-v1`), `d7f6b7d` (Antigravity prototypes), `a4d873d` (OmniRush handoff), `bbf5aba`
**Deployment:** local-only; do not push or deploy

## Latest milestone — Art-Direction Overhaul V4 (`?prototype=art-direction-v4`)

We implemented **Art Direction V4** (`http://127.0.0.1:8003/?prototype=art-direction-v4`) on an isolated branch (`antigravity/aastha-art-direction-v4`) while keeping all earlier designs (`/?prototype=interactive-v3`, `/?prototype=living-skin`, `/`, `/?prototype=direction1`, `/?prototype=direction2`) 100% functional.

- Art Direction V4 (Treatment A Default — `Newsreader + Manrope`): `http://127.0.0.1:8003/?prototype=art-direction-v4`
- Art Direction V4 Treatment B (`Cormorant Garamond + Manrope`): `http://127.0.0.1:8003/?prototype=art-direction-v4&type=B`
- Art Direction V4 Treatment C (`Instrument Serif + Plus Jakarta Sans`): `http://127.0.0.1:8003/?prototype=art-direction-v4&type=C`
- Preserved Interactive V3: `http://127.0.0.1:8003/?prototype=interactive-v3`
- Protected Living Skin Editorial: `http://127.0.0.1:8003/?prototype=living-skin`
- Baseline CMS v37: `http://127.0.0.1:8003/`
- Capture script: `node tools/capture_v4_art_direction.cjs`
- Portable review package: `audit-artifacts/v4-art-direction-review/` and `audit-artifacts/v4-art-direction-review.zip`
- **Approval Gate:** Wait for owner and ChatGPT review of Art Direction V4 (including the 3 typography treatments and 18-item photography contact sheet) before promoting a direction or expanding to inner page templates.

## Previous milestone (30 October 2026) — Interactive V3 (*Skin, Seen Differently*) & Protected Living Skin Comparison

We implemented **Interactive V3 — *Skin, Seen Differently*** (`http://127.0.0.1:8003/?prototype=interactive-v3`) on an isolated branch (`antigravity/aastha-interactive-v3`) while preserving **The Living Skin Editorial** (`http://127.0.0.1:8003/?prototype=living-skin`) 100% intact.

- Interactive V3 preview: `http://127.0.0.1:8003/?prototype=interactive-v3` (also aliased at `/?prototype=v3` and `/?prototype=skin-seen-differently`)
- Protected Living Skin Editorial preview: `http://127.0.0.1:8003/?prototype=living-skin`
- Baseline CMS v37: `http://127.0.0.1:8003/`
- Earlier Antigravity prototypes: `http://127.0.0.1:8003/?prototype=direction1` and `/?prototype=direction2`
- Capture scripts: `node tools/capture_v3_skin_seen_differently.cjs` and `node tools/capture_living_skin.cjs`
- Portable review package: `audit-artifacts/v3-creative-review/` and `audit-artifacts/v3-creative-review.zip`
- **Approval Gate:** Wait for owner and ChatGPT three-way comparison review (Original Concept vs. Living Skin vs. Interactive V3) before promoting a direction or building the remaining homepage sections.

## Previous milestone (29 October 2026) — Living Skin Editorial (First Two Screens Gate)

We implemented **The Living Skin Editorial** (`http://127.0.0.1:8003/?prototype=living-skin`), covering **Experience A (Cover Hero)**, **Experience B (Kinetic Editorial Transition)**, and **Experience C (Living Typographic Concern Stage)**. Both earlier rejected prototypes (`?prototype=direction1` and `?prototype=direction2`) and the baseline v37 homepage (`/`) remain preserved.

- Working local preview: `http://127.0.0.1:8003/?prototype=living-skin`
- Baseline CMS v37: `http://127.0.0.1:8003/`
- Capture script: `node tools/capture_living_skin.cjs`
- Local evidence directory: `audit-artifacts/living-skin/`
- **Approval Gate:** Wait for owner and ChatGPT visual review of the first two screens before implementing the remaining homepage sections (Treatment Atelier, Process Story, Doctor Feature, Two Jammu Centres, and Consultation Footer).

## Previous milestone (27 October 2026) — service marquee restoration

The concept-v2 service marquee is restored between hero and clinic facts. It uses
one server-rendered list, one inert visual clone, a 48-second transform loop,
hover/focus and explicit Pause/Resume, offscreen/hidden-document suspension and a
wrapping static reduced-motion presentation. No library was added.

- Working CMS: `http://127.0.0.1:8001/`
- Before/concept/after screenshots and video player:
  `http://127.0.0.1:8002/marquee-review.html`
- Review artifact: `audit-artifacts/marquee-review.html`
- Preservation inventory: `docs/AASTHA_2_0_PROGRESS.md`, 27 October entry.
- Focused browser regression: `node tools/check_service_marquee.cjs`; if needed,
  set `NODE_PATH` to the existing isolated Playwright installation below.
- Browser evidence: `audit-artifacts/marquee-check/results.json`.
- Current matched mobile Lighthouse: 74 → 75, LCP 4993 → 4978ms; essentially
  unchanged and still outside target. Reports: `marquee-before-mobile-lighthouse.json`
  and `marquee-after-mobile-lighthouse.json` under `audit-artifacts/`.

Next candidates require approval: (1) treatment rail drag reliability and existing
contrast/ARIA debt, (2) concern-state visual character, (3) facts entrance, then
chapter navigation. The mouse drag probe ended at scrollLeft 0 while Next moved
300px; do not describe the entire rail as verified working.

The review-only file server can be restarted with:
`python -m http.server 8002 --bind 127.0.0.1 --directory audit-artifacts`.
The existing isolated browser tools are at
`C:\Users\GIGABYTE\AppData\Local\Temp\agent-tmp\aastha-playwright\node_modules`.

## What is already done

The homepage hero has been refined inside the existing Wagtail/Django CMS to
match the strongest visual qualities of the static editorial concept:

- Concept-aligned headline: “Dermatology, with clarity.”
- Scoped v37 homepage header: quieter 66px navigation, hidden utility topbar,
  quiet Explore control and gold Book control.
- Approved real Dr. Cheena Langer portrait retained as responsive WebP renditions
  (`max-420x900` / `max-596x900`), with Round 2's top-aligned viewport crop.
- Hero desktop/mobile composition, CTA hierarchy, caption and whitespace refined.
- Local Cormorant Garamond and Manrope font files loaded without Google Fonts.
- Motion 13.4 remains the only hero animation runtime; reduced motion is intact.
- Existing homepage interactions, booking, WhatsApp, keyboard selection and mobile
  quick actions remain functional.
- Round 2 tightened the desktop hero, restored controlled wine depth, removed the
  visible seam, reduced the portrait panel height, fixed the homepage hamburger
  geometry through 820px, and replaced the duplicate legacy mobile action bar
  with the styled v37 quickbar. The approved portrait and all clinical copy are
  unchanged.

Do not redesign the concern explorer, treatment rail, atlas notes, care process,
doctor, locations, footer or other page families until the owner approves the
hero.

## Exact files to inspect first

```text
AGENTS.md
docs/AASTHA_2_0_CREATIVE_DEVELOPMENT_BRIEF.md
docs/OMNIRUSH_HANDOFF_2026-10-19.md
EDITORIAL_V37_ROLLOUT.md
home/templates/home/editorial_v37/homepage.html
home/templates/home/home_page.html
home/templates/home/partials/editorial_v37_assets.html
home/static/css/editorial-v37-home.css
home/static/css/editorial-v37-shell.css
frontend/src/motion-runtime.js
home/test_homepage_performance.py
home/test_homepage_interactions.py
```

Also inspect the current working tree before changing anything. Preserve
`audit-artifacts/`, `.lighthouseci/`, and any unrelated work. Never run `git clean`,
`git reset --hard`, destructive checkout or rebase.

## Restart local preview

From the repository root:

```bash
DJANGO_SETTINGS_MODULE=aastha_cms.settings.dev AASTHA_EDITORIAL_V37=1 SECRET_KEY=local-development-only ".venv/Scripts/python.exe" manage.py runserver 127.0.0.1:8001 --noreload
```

Verify `http://127.0.0.1:8001/` returns `200` and is the CMS v37 page, not the
older port-8000 preview. Confirm the rendered hero requests local fonts, the
approved local portrait and `/assets/ui/motion-runtime.js`.

## Existing evidence

Hero comparison captures:

```text
audit-artifacts/hero-final-viewport-concept-desktop.png
audit-artifacts/hero-final-viewport-cms-desktop.png
audit-artifacts/hero-final-viewport-concept-mobile.png
audit-artifacts/hero-final-viewport-cms-mobile.png
audit-artifacts/hero-final-comparison-metadata.json
audit-artifacts/hero-final-functionality.json
audit-artifacts/hero-final-axe.json
```

Round 2 evidence:

```text
audit-artifacts/hero-round2-desktop.png
audit-artifacts/hero-round2-mobile.png
audit-artifacts/hero-round2-functionality.json
audit-artifacts/hero-round2-axe.json
```

Historical Round 2 Lighthouse reports (see latest milestone above):

```text
.lighthouseci/lhr-1793004461761.json  # desktop: performance 0.98, LCP 1003ms
.lighthouseci/lhr-1793004481557.json  # mobile: performance 0.75, LCP 4999ms
```

Mobile Lighthouse still misses the 2.5s LCP target. Do not claim that target is
met. Investigate only after hero approval, beginning with the simulated mobile
render delay and critical CSS/image preload behavior.

## Checks to reuse, not repeat broadly

```bash
DJANGO_SETTINGS_MODULE=aastha_cms.settings.quality AASTHA_EDITORIAL_V37=1 PUBLIC_SITE_URL= SECRET_KEY=quality-gate-only-not-for-production ".venv/Scripts/python.exe" manage.py test home.test_homepage_performance home.test_homepage_interactions home.test_editorial_v37 home.test_accessibility_contrast
DJANGO_SETTINGS_MODULE=aastha_cms.settings.quality AASTHA_EDITORIAL_V37=1 PUBLIC_SITE_URL= SECRET_KEY=quality-gate-only-not-for-production ".venv/Scripts/python.exe" manage.py check
node --check home/static/js/site.js && node --check home/static/js/editorial-v37.js && node --check home/static/js/editorial-v37-home.js && node --check home/static/js/editorial-v37-index.js
npm --prefix frontend run build
```

The focused Django suite passed with **38 tests**. `make test` was attempted but
GNU Make is unavailable on this Windows workstation; use the exact Django command
above. Do not install a global replacement just for this checkpoint.

## Current approval gate

The hero-to-content marquee milestone is complete locally. Wait for explicit
owner visual approval before implementing any inventory item or changing the
concern explorer, treatment rail, atlas notes, care process, doctor, locations,
footer or other page families.
