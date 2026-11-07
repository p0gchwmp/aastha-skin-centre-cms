# The Care Edition homepage review

The owner approved The Care Edition on 7 November 2026 as the creative foundation,
with the Signature Edition's interaction ambition retained. This candidate stops
at the first complete homepage review gate.

## Preservation and selection

The worktree at C:/Projects/aastha-care-edition starts from reviewed checkpoint
e4243a8e74a580fcefef3d011ddb5c42c9aebbe4. Git confirmed all 41 commits beyond
handoff/omnirush-2026-10-19 remain ancestors. The original checkout had no tracked
diff. A private preservation manifest records the 2,334 untracked files actually
present at implementation start, compared with the earlier research count of
138. The original checkout and its untracked files stay in place.

The candidate uses branch omnirush/care-edition-prototype. The worktree reuses
the existing pinned Python and frontend dependencies and has its own copy of
the public review SQLite fixture, media and collected static files.

Run the following from this worktree using the existing dependency environment.

```powershell
npm --prefix frontend run build
.\.venv\Scripts\python.exe manage.py collectstatic --noinput --settings=tools.care_review_settings
.\.venv\Scripts\python.exe tools/serve_complete_review.py --care
```

The candidate is http://127.0.0.1:8021/. Add ?prototype=richness to compare the
reviewed complete site, ?prototype=flagship-rich for the Signature Edition, or
?prototype=complete for the earlier complete-site rendering. All older prototype
selectors remain available. The setting CARE_LOCAL_REVIEW and a loopback host,
homepage route and AASTHA_EDITORIAL_V37=1 are required. Other routes continue
the existing richness renderer. Production defaults acquire no new opt-in.

## First correction

Before homepage changes, the acne-scar gallery heading reproduced the research
defect at 390 by 844 under dark preference. Axe reported 1.25:1 contrast against
the dark panel. The gallery now owns --results-ink and applies it directly to its
heading. The measured ratios after repair were 17.64:1 dark and 13.86:1 light,
with no axe findings in either initial check. Image data and gallery behavior
were retained. The downloadable evidence contains heading crops and numerical
findings, excluding clinical photographs.

The retained-renderer audit also found the older paragraph-style gallery label
at 1.82:1 in light mode. Its light foreground now uses the established wine
colour through the existing accessibility layer. The more specific dark
foreground continues to use the existing luminous accent.

## Composition and useful interaction

- The opening uses upright Manrope, an immediate request action, the genuine
  physician portrait and a restrained textile detail behind the portrait plane.
  The proposed headline is “Your skin. A clearer conversation.” It is creative
  copy for this review. The portrait's finite 600 ms settlement starts from an
  already visible composition.
- Concern choices reveal published guides and one live result message. On mobile
  the guide links precede illustrative imagery. Return restores the selected
  concern's focus. Modified link activation preserves ordinary navigation.
- Four descending sheets have separate jobs, linking to an existing concern
  guide, physician, journal article and clinic directory. Their useful text stays
  clear of the heading. All four desktop links remain reachable during the finite
  scroll scene. Keyboard focus gives them a stable reading position. Mobile
  places controls above the native swipe rail and titles/links before imagery.
- The doctor and five-stage assessment narrative establish the practice before
  the optional treatment exhibition. The narrative's changing word and selected
  stage follow the existing published explanation. Repeated macro swaps were
  removed from this companion graphic.
- The exhibition retains native scroll, pointer dragging with link protection,
  buttons and keyboard edges. Different photo proportions create an edited
  rhythm. Mobile puts useful links before the supporting excerpt.
- Journal, actual branch details, consultation questions and reception-confirmed
  request paths complete the page. The care catalogue becomes a compact utility.
  Existing form fields, controllers and inner-page interactions continue.

## Stageshow review and toolkit decision

Studied SKILL.md, craft, framing, motion, rehearse and teaching, plus the hero-grid,
overlap and form-error examples and composition teaching pairs. The useful
methods are static composition before motion, one focal subject, intentional
overlap, separate compact composition, visible input consequences, and rehearsal
of intermediate states and interruptions.

The existing Impeccable, Hallmark and animation review skills already cover
tokens, accessible controls and motion mechanics. Existing Playwright supports
the required real interaction recordings. Stageshow's distinctive kit authors
illustrations of product UI, while this deliverable uses real website controls.
Its source was studied directly. No agent skill was installed and no Stageshow
kit or new runtime dependency was added. The Codex skill installer was inspected
without executing it. Reference copies remain outside the website worktree.

Source https://github.com/benjitaylor/skills/tree/main/stageshow

## Visual polish and rehearsal

A fresh-eye review compared the real captures with the supplied minimal study
and the reviewed baseline. It identified broken 320 px word wrapping, a delayed
mobile portrait, repeated photography, inaccessible placement of early links,
and ambiguous folio pagination. The candidate fixes those findings, restores a
wine portrait plane, moves controls toward the relevant input and reduces
repetition. A second still review found no remaining material composition
blocker in the refreshed captures. It correctly limited its verdict to stills.

The browser evidence separately exercises desktop/mobile input and records the
real destination pages. Screenshots include reduced-motion endpoints and no-JS.
The final package reports the tested SHA, exact checks and measured scope.

## CMS, media, and release boundary

Changed templates are the local Care homepage and folio, selector integration,
and conditional asset loading. New destinations read live Wagtail Page records.
No CMS fields or migrations were introduced. The normal Wagtail editor is
covered by an authenticated temporary-test-user check.

Media uses the existing approved Dr. Cheena Langer portrait and existing local
licensed editorial WebPs. The portrait is not synthesized, filtered or upscaled.
No new physician, clinic, equipment, patient or result photograph was introduced.
Real environmental physician and branch/equipment photography remain the main
commissioning gaps. Existing provenance records remain authoritative for the
specific files used. Unresolved older V4 asset gaps are outside this candidate.

The quality workflow gains isolated Care branch and pull-request triggers.
It was prepared locally. No remote workflow result or hosted performance is
claimed. Full inner-family visual renovation and whole-site release approval
follow the owner's homepage decision. No push or deployment belongs to this gate.
