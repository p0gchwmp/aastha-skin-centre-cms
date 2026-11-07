# Aastha — Skin in Context / Studio Cut v2

The owner-supplied complete creative build and reference addon supersede older homepage-only approval gates. Work through all six sprints locally, then stop before publishing.

## Direction contract

THESIS: Skin in Context treats care as a visual publication whose questions lead to real published information and a conversation with reception.

OWN-WORLD: Bricolage Grotesque display and Manrope reading; deep botanical ink, paper, wine, rose, sage and apricot with defined roles. Original open-stroke controls and actual photography, with clinical imagery kept distinct from illustrative material.

STORY: Understand the practice, explore a concern, read a treatment, meet the doctor, choose a branch and prepare a request. No diagnosis, personalized medical advice or invented outcome.

FIRST VIEWPORT: A full-width typographic masthead above a broad, cropped photographic study; a deliberate consultation cut-in and a genuine physician/qualification band. The alternative arch cover remains available for comparison. Both are actual Wagtail renders using identical source content.

FORM: Owner-pinned Skin in Context; two code-led experiments selected by browser evidence and independent critique. No random theme or automatic kit import. No new concept-selection round is required: the controlling owner brief explicitly says proceed and choose from recorded tests.

FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance.

## Sprint record

- Sprint 0: protected worktree and content copy, preservation manifest, gallery fixes retained, baseline gaps recorded.
- Sprint 1: 89 distinct source URLs inventoried; live browser attempts for 51 public pages plus longer key-reference captures, 37 separate repository README/license attempts; new matched photos; drawn control family; two CMS covers; query-selected Motion/GSAP experiment.
- Sprints 2–3: full homepage and family-level templates implemented. Early independent review identified and triggered fixes to cover overlap, care diagram labels, macro repetition, missing local renditions and repeated family openings.
- Sprints 4–5: browser, accessibility, content/SEO, editor, performance, recordings and review packaging remain required before final handoff. See final review report for measured completion; this log is not a test pass.

## Skill decisions

Read installed frontend-design, Impeccable 4.8 and project Hallmark 2.0; reviewed current Taste 2.5.1, Stageshow and official GSAP core/timeline/ScrollTrigger/Flip/Draggable/performance sources in an isolated development folder. No global skill installer or hooks executed. Taste's new preset/contact-fiction/one-screen policies conflict with the owner's real medical website and retained functionality; use its photography, plain copy and rendered-audit lenses, not those defaults. Hallmark custom craft is used without dealing a theme. Stageshow supplies static framing, stable neighbors, compact composition and filmed rehearsal, never faux clinic controls. GSAP 3.15.1 is pinned locally, dynamically imported solely by `?engine=gsap` for comparison; default runtime remains Motion until measured evidence justifies a change.

## Preview

Build: `npm --prefix frontend ci --ignore-scripts --no-audit --no-fund`, `npm --prefix frontend run build`, then set `DJANGO_SETTINGS_MODULE=tools.studio_review_settings`, `AASTHA_EDITORIAL_V37=1`, and run `.venv/Scripts/python.exe manage.py collectstatic --noinput`.

Serve: `.venv/Scripts/python.exe tools/serve_studio_review.py --port 8031`.

The existing isolated fixture must be present under `audit-artifacts/v5-runtime`. Never point this helper at production. Root is the new candidate. `?cover=context` is the alternate cover; `?engine=gsap` selects the comparison. Protected earlier variants retain their query selectors. The original Care server at port 8021 remains a separate unchanged baseline.
