# Aastha 2.0 progress

**Updated:** 19 October 2026
**Working branch:** `omnirush/website-renovation`
**Base commit at start of this milestone:** `906c3bf`
**Deployment status:** local-only; no Render or production changes

## Current milestone

Milestone A is focused on two confirmed public defects. The v37 visual system and
the legacy rollback renderer remain intact. The creative direction below is a
proposal for the approval checkpoint; no broad visual redesign has been started.

## Completed in this milestone

### Karan Nagar address contrast

- Added a final-cascade rule for the dark `.v37-clinic-card` address.
- The address now uses opaque `#fffaf6` on `#681431`, a measured contrast ratio
  above 11:1 and therefore above WCAG AA for normal text.
- The rule is scoped to editorial v37 and loaded after the existing dark-mode
  correction, so `AASTHA_EDITORIAL_V37=0` remains a safe rollback.
- Added a regression contract for CSS load order, the explicit foreground and
  opacity reset, and the contrast calculation.

### Conditions directory empty state

- `ContentIndexPage` now exposes whether it has any live, public child pages
  before pagination.
- The v37 and legacy renderers distinguish an actually empty directory from a
  search that matches no cards.
- The public empty state says that condition guides are currently unavailable
  and directs a person with a skin concern to request individual assessment.
- Public editor/admin instructions were removed from this empty state.
- The v37 search empty state is shown only when published cards exist and the
  current query matches none of them.
- Added tests for flag-on/flag-off rendering, live/public filtering, and search
  empty-state gating.

## Changed files

- `home/models.py` — published-child state for directory contexts.
- `home/templates/home/editorial_v37/index.html` — v37 condition and search
  empty states plus the client-state data attribute.
- `home/templates/home/content_index_page.html` — legacy-safe public empty state.
- `home/static/js/editorial-v37-index.js` — search empty-state gating.
- `home/static/css/editorial-v37-release-gate.css` — opaque high-contrast clinic
  address rule.
- `home/test_accessibility_contrast.py` — Karan address regression contract.
- `home/test_editorial_v37.py` — Conditions directory regression coverage.
- `.nvmrc`, `frontend/package-lock.json`, `Dockerfile`, `Makefile`, and
  `.gitignore` — pinned frontend runtime, reproducible dependency installation,
  container build/run path, offline test entry point, and local-only build output
  exclusions.
- `README.md` — exact local setup, run, test, build and deployment-boundary notes.

## Established remaining QA debt

These items remain from the existing Phase 1 evidence and are not claimed fixed
by this milestone:

- homepage hero can fall back to `personalised-plan-512.webp` locally;
- homepage desktop CLS was measured around 0.206;
- representative mobile LCP exceeded the 2.5s target;
- Lighthouse SEO was reported at 69 and needs root-cause investigation;
- concept-preview and CMS-staging composition are not yet fully synchronized;
- image loading, responsive composition, and complete release-gate evidence still
  need fresh verification on the final feature SHA.

The pre-existing `audit-artifacts/` directory is intentionally preserved and is
not part of this source change.

## Proposed Aastha 2.0 creative direction — approval checkpoint

### North star

Build an **editorial clinical atlas**: a calm, image-led way to move from what a
person is noticing to medically responsible information, then to a consultation
request. The experience should feel authored and memorable without turning care
into entertainment. The CMS remains the source of truth for pages, clinic facts,
doctor content, images, SEO and booking pathways.

### Design system

- **Display type:** the existing Cormorant Garamond face for expressive, short
  headlines and section pivots. Use restrained line lengths, balanced wrapping,
  and no animated text that is absent from the accessible DOM.
- **Supporting type:** the existing Manrope face for navigation, labels, body
  copy, forms and clinical notes. Keep body copy at readable sizes and measure
  line length rather than enlarging every element for effect.
- **Palette:** warm paper `#f4efe7`, soft paper `#eee6dc`, ink `#171315`, muted
  text `#655d60`, wine `#86163f`, deep wine `#5b0d2a`, and restrained gold
  `#b99766`. Dark sections use near-black ink with warm ivory text. Every new
  pair must be checked against WCAG AA; gold is for labels/rules, not long body
  copy.
- **Layout:** a 12-column desktop composition with a generous outer shell,
  editorial offsets, 1px rules and deliberate empty space. At mobile, collapse
  to one column, preserve the order of clinical information, and use horizontal
  rails only where touch and keyboard controls remain obvious.
- **Surfaces:** no gradients, glass cards or decorative card farms. Prefer paper
  fields, dark evidence panels, asymmetrical image crops and quiet borders.

### Photography and content art direction

Use approved Dr. Cheena Langer and clinic photographs when the page makes a
factual claim about the doctor or a branch. Use original or properly licensed
editorial imagery for atmosphere: skin texture, material, light, tools and
quiet portrait details. Never hotlink Pinterest, fabricate patients or clinical
outcomes, use generated doctor likenesses, or imply that decorative imagery is
medical evidence. Captions and alt text should identify meaning, not embellish a
claim.

### Page-by-page choreography

1. **Homepage — “begin with noticing”:** a composed hero pairs one clear
   clinical proposition with an approved visual and an always-visible booking
   path. The next beat is a concern explorer that changes educational routes,
   never diagnoses. Follow with a treatment rail, the care-process story, a real
   doctor feature, two location panels, and a final consultation request.
2. **Conditions and hair concerns — “the atlas”:** retain searchable directory
   routes, but make the first interaction a calm choice by concern/body area.
   Cards should expose short context and a clear guide link; empty, loading and
   no-match states must remain medically clear and never suggest a diagnosis.
3. **Treatment pages — “understand before choosing”:** use a strong editorial
   lead, a suitability/context matrix, treatment steps, clinical notes and
   related education. Use controlled reveal or tab swaps for information density,
   not a carousel that hides important content.
4. **Doctor profile — “credibility in focus”:** lead with the approved portrait,
   verified MD Dermatology, Venereology & Leprology credential and specialist
   areas already in the CMS. Follow with approach and approved media; do not add
   invented awards, affiliations, outcomes or testimonials.
5. **Locations — “make the visit easy”:** keep Karan Nagar/Amphalla and Paloura
   side by side on desktop and stacked on mobile. Address, reception hours,
   doctor slot guidance, call, directions and consultation request must be in the
   first readable view. Same-day confirmation language remains explicit.
6. **Appointment/contact — “a request, not a promise”:** reduce visual noise,
   keep the existing form and WhatsApp request contract, show the two phone
   routes, and explain that reception confirms the request. Preserve validation,
   analytics and keyboard flow.
7. **Blog and education — “read with confidence”:** use a quieter reading
   layout with topic navigation, related treatments/concerns and visible medical
   context. Avoid turning educational content into sales claims.

### Motion strategy

The smallest effective toolkit is the one already present: Motion 13.4.0 in the
existing Vite island, native CSS transitions, `IntersectionObserver`, and
progressive enhancement in the current editorial v37 JavaScript. Keep one motion
runtime. Do not add GSAP, Lenis or Three.js in the next prototype.

- Use Motion for one hero entrance sequence, one image reveal/parallax treatment,
  and meaningful content swaps in the concern/treatment explorers.
- Use CSS for focus, hover, pressed states and simple image crops.
- Use native scroll snapping/overflow for touch rails; do not hijack scrolling.
- Consider GSAP/ScrollTrigger only if a reviewed homepage storyboard proves that a
  pinned narrative cannot be maintained with the current runtime. Lenis is not
  justified until real mobile testing shows a benefit without scroll or focus
  regressions. Three.js has no current clinical or performance justification.
- `prefers-reduced-motion` must disable entrances, parallax and smooth scrolling;
  the same content and controls remain immediately visible and keyboard usable.

### Mobile, accessibility and performance constraints

- CTAs, call, WhatsApp and directions remain visible without waiting for motion.
- Every explorer has semantic controls, roving/explicit keyboard behavior,
  visible focus, live status where content changes, and a no-JavaScript reading
  path.
- Reserve image dimensions, use responsive Wagtail renditions and preload only
  the true LCP candidate. Do not trade away content or contrast for Lighthouse
  scores.
- Verify desktop and mobile representative routes with Django contracts,
  Playwright/axe where available, Lighthouse, image checks and reduced-motion
  browser checks before a homepage approval review.

## Verification record

The Conditions-focused agent ran:

```text
".venv/Scripts/python.exe" manage.py test home.test_editorial_v37.EditorialV37RolloutTests home.test_editorial_v37.ConditionsDirectoryEmptyStateTests
Ran 19 tests in 0.832s — OK

".venv/Scripts/python.exe" manage.py test home.test_editorial_v37
Ran 25 tests in 0.927s — OK

node --check home/static/js/editorial-v37-index.js — passed
git diff --check — passed
```

Fresh verification in the repository `.venv` then ran:

```text
".venv/Scripts/python.exe" manage.py test home.test_accessibility_contrast.AccessibilityContrastContractTests home.test_editorial_v37.EditorialV37RolloutTests home.test_editorial_v37.ConditionsDirectoryEmptyStateTests
Ran 23 tests in 0.323s — OK

npm --prefix frontend run build — passed (Vite 8.2.2, 2192 modules transformed)
node --check home/static/js/editorial-v37-index.js — passed
node --check home/static/js/editorial-v37-release-gate.js — passed
git diff --check — passed
```

`make test` could not be invoked on this Windows workstation because `make` is
not installed; its equivalent Django command above passed. Docker image build
was not run because Docker is not installed locally. No global tools were
installed and these are environment limitations, not application failures.

## Next milestone and approval needed

Next: run the focused contrast and Conditions tests in the repository environment,
run the frontend build/static checks, review the combined diff, and commit this
bounded Milestone A change without deploying. Then pause for owner feedback on
the creative direction above before substantial homepage redesign work.

**Approval required:** choose whether to proceed with the “editorial clinical
atlas” homepage direction and its current Motion-only toolkit. No production,
Render staging, DNS, database, or deployment action is requested.
