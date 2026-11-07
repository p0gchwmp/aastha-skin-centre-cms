# AASTHA 2.0 — Creative Implementation Reset
## From incremental refinements to a demonstrably original sitewide experience

**Issued:** 7 November 2026  
**Creative authority:** Owner + independent creative-direction review  
**Implementation environment:** existing local Codex project; Django 6 / Wagtail 7.4 / Vite / Motion 13.4  
**Safety:** local work only; no push, staging, Render, DNS, database reset or production modification.

## The central correction

The Care Edition at `111a7e7` is a clean, fast, accessible **homepage candidate**, not fulfillment of the owner's substantial reference research and artistic brief. Its own implementation report says it added **no new image, font or runtime assets**; 11 older variants remain preserved; **other routes keep the previous richness renderer**. In the comparison evidence the opening still reads as typographic copy beside a framed physician portrait, and many chapters continue the same familiar editorial blocks. Care also changes five earlier treatment-style sheets into four guide/doctor/journal/location doorways. These are legitimate functional choices, but not a meaningful expansion of design ambition.

**New definition of success:** a visibly transformed **entire site**, with original art direction, a credible curated asset library, clearly differentiated page-family visual storytelling, novel purposeful interactions and substantial real content. This is not measured by number of npm installs or abstract components. Every new feature must serve a visitor task and show a convincing rendered difference.

## A. Preserve everything and establish the source of truth

1. Open the **actual** Codex project `C:\Projects\aastha-skin-centre-cms`. Verify Git status, worktrees, branches, remotes and the local design files. Do not assume `111a7e7` is on the main checkout: the Care Edition report places it in a **separate worktree** `C:\Projects\aastha-care-edition` on `omnirush/care-edition-prototype`. The older source is reportedly `e4243a8` on `codex/aastha-sitewide-visual-enrichment`.
2. Never replace the main checkout with a clone. Preserve earlier visual variants, untracked audit artifacts, patient-data exclusions and existing renderers. Do not `git clean`, destructive reset or rebase.
3. Create a new isolated **local worktree or branch** for the major design work, e.g. `codex/aastha-studio-cut-v1`, verifying its base. **Use the already complete sitewide richness implementation as the functional/content baseline; selectively port the Care Edition contrast fix, technical optimizations and genuinely improved pieces. Do not simply extend the Care-only homepage at the expense of the existing sitewide renderer.** Keep the Care Edition and richness renderer previewable for side-by-side comparison.
4. Read `AGENTS.md`, the Work creative atlas, `Aastha-Creative-Direction.md`, `Codex-Implementation-Prompt.md`, the source files for the Signature/Flagship/Care variants, and the existing media manifests. Distinguish installed skills from referenced skills.
5. Reproduce and preserve the fixed gallery contrast in **both** older and new rendering paths. Track the six inherited release findings separately; do not hide/disable the audits.

## B. References → implemented decisions (mandatory accountability)

Create `docs/AASTHA_REFERENCE_TO_IMPLEMENTATION.md` with one row for every source below: **observed interaction with evidence / adaptation concept / specific route(s) / source file / test and screenshot / included, adapted or rejected with reason**. If access to a reference is blocked, label it blocked and work from authenticated source material, not imagination. Do not merely list URLs in a report.

| Source | What it contributes | Specific Aastha implementation target |
| --- | --- | --- |
| Drink NIRO / allthingsniro | Coherent distinct brand world; energetic product storytelling | Opening camera/staging and a coordinated hero→marquee→atlas transition; clinical subject, not soda tropes |
| All Things WTF / WTFund | Editorial discovery, expressive typography, exploratory galleries | Strong chapter navigation, useful pointer/touch previews, a memorable treatment exploration path |
| Original Aastha editorial concept | Existing best-owned interactions: marquee, route finder, drag rail, progress, scroll story | Restore the strongest functions that got simplified; improve choreography, media and readability |
| Living Skin Editorial | Warm editorial atmospheric composition | Reuse its strengths in light interludes, physician story and typography where appropriate |
| Signature/Flagship | Descending treatment folio, atlas, five-stage care, useful content | Preserve and **enhance**, rather than replace with basic static cards or non-treatment doorways |
| Bencho | Tactile micro-interaction ideas: card stack, image trail, flap board, drag, controls | Select 2–3 behaviors for treatment gallery, navigation and care controls; adapt without importing React wholesale |
| Iconly | Consistent icon family, state variants and deliberate geometry | Design a small custom Aastha icon set (appointment, navigation, care, locations); verify icon rights |
| Rishi Thakor portfolio | Interactive entrance/chapter narrative and personal credibility | A distinctive, source-backed doctor-profile storytelling scene and meaningful between-page transitions |
| Klime Studio avatar tutorial | Craft of original illustration/assets; if accessible | Investigate editorial illustrations; **do not use synthetic doctor/patient likenesses** |
| GetLayers named design studies (Auralis, Brewns, Codescan, Dantora, Evolve, Kumo, Flora, Longplay, Aerra, Artefakt) | Distinct design compositions and responsive art direction | Borrow 2–3 *principles*, never clone templates; document examples and reject irrelevant styles |
| Chande Bootcamp | Handmade editorial collage and spatial storytelling | A grounded clinic/journal editorial montage if real rights-cleared media supports it |
| Why Zero University | Interactive progression and meaningful cause-effect | Patient-journey/atlas progression, without destructive gimmicks or high-cost 3D city |
| Son Daven | Cinematic transitions and visual atmosphere | Honest documentary clinic/patient-journey photography and restrained cinematic reveal |
| Ffern / Aesop / Typology / Kinfolk / The Gentlewoman | Visual editing, premium photography and reading | Image placement, captions, article rhythm and restrained palette variations |
| Obys / REJOUICE | Screen choreography, timing, editorial art direction | One signature long-form transition, well-scoped and fully accessible |
| 60fps.design / footer.design / recent.design / godly.website | Interaction research, exceptional endings and reference discovery | Mobile microinteraction calibration, exceptional footer, documented link-focused inspiration |
| Stageshow (Benji Taylor) | Frame composition, readable static posters, rehearsal, cause/effect | Design review/recording process; avoid faux-UI React as an actual clinic interface |
| Taste Skill / Impeccable / Hallmark / Frontend Design | Independent critical lenses | Audit for repetition and poor design; **do not apply automatic prepackaged themes** |
| GSAP skills / GSAP | Coordinated advanced timeline and ScrollTrigger techniques | One justified prototype only if current Motion implementation cannot deliver the approved concept |
| Lenis | Smooth-scroll behavior | Only if compatibility with sticky/pinned clinical sections, keyboard and reduced motion is demonstrated |
| React Bits | Animated React component references | Study behavior; rebuild in existing vanilla/templated stack when justified, no React migration |
| Vanta / Three / OGL / CurtainsJS / R3F / Postprocessing | WebGL/3D capabilities | Research only until a coherent, clinically useful *specific* scene is storyboard-approved and profiled |
| Transitions.dev / Playwright CLI | Transition idioms and browser testing | Evaluate targeted patterns; use existing Playwright where adequate |
| Design Extract | Layout/design-system inspection | Study source relationships lawfully; no copying proprietary code/assets |

**No check-the-box implementation:** at least **six visibly differentiated, meaningful improvements** must be directly traceable to observed source principles, with screenshots/recordings and page family attached. At least **three** should change the visual composition, not just hover timing or copy. The above list is an investigation catalog, not an instruction to ship every library or aesthetic.

## C. Visual system: distinctive Aastha, not generic luxury clinic

Design the full site as a **living skin and care publication**: warm, knowledgeable, tactile and human. The artwork should feel authored. Use a deliberate range of editorial scenes instead of one endless ivory/wine/serif template.

**Composition:** generous but structured grid; intentional image crops and occasional bleed; counterpoint of portrait, clinically appropriate photo details and editorial type; strong narrative transitions. Alternate high-energy signature scenes with calm, readable ones. No generic cards as default; use a card-like surface only when grouping materially helps cognition. No gimmicky orbital diagnostic pins, fake science marks, random particles or meaningless luxury gold.

**Typography:** retain readable base; art-direct display and utility weights by chapter, not repeated oversized serif lines. Make deliberate line breaks and alignments. Ship responsive type specimens for mobile and desktop before expanding to all templates. Keep a consistent two-family maximum barring a concrete justification.

**Colour:** wine/paper identity remains, but derive controlled secondary scene colours from licensed photo material. Use selected warm apricot, muted sage and deep petrol where they create meaningful contrast. Do not assign arbitrary specialty colour codes or fill every section with a different tinted slab.

**Small signature details:** original icon family; treatment-index markers tied to real taxonomy; meaningful hover/focus labels; precise arrow geometry; delicate chapter rails; media credit/caption language; link underlines/reveal microbehavior; consultation status states; tactile buttons with excellent focus/press responses. These are not a license to decorate every paragraph.

## D. Required assets — this work must make **real progress**

Existing Care Edition added no new images and uses the earlier approved portrait/editorial macros. It is not reasonable to deliver another version with only rearranged repeated textures.

1. Inventory current published Wagtail image assets, approved Aastha photography, existing licensed WebPs, metadata and actual treatment-galleries. Separate clinical/patient assets from marketing media.
2. Build a **visual asset contact sheet** identifying the best 12–20 *candidates* across skin, hair, clinic environment, actual instruments and journal; avoid 20 random skincare stock photographs. Mark each `approved`, `commercially licensed illustrative`, `reference only`, or `owner approval required`.
3. Where legally and ethically appropriate, introduce **at least six newly selected and genuinely distinct** rights-cleared editorial/illustrative visual assets across the full site; do not use them as clinical proof. This is conditional on real rights and relevance; if unavailable, show asset vacancies and substitute an intentionally designed typographic scene—not invented procedures or false clinic photographs.
4. Build an **original vector/graphic micro-system**, e.g. a skin-texture abstract made from typographic/graphic geometry (not diagnostic claims), line illustrations of non-patient clinic topics, original section markers and state icons. Source vectors must be editable and performance budgeted. No imitation of copyrighted brand icon packs or clinical diagrams without rights.
5. Produce the **owner photography shot list** (doctor environmental portrait horizontal/vertical; both branch exterior/wayfinding/interior; real doctor consultation; approved device still-lifes; optional staff with consent). These remain outstanding until actual images are supplied.
6. Create `docs/AASTHA_MEDIA_RIGHTS.md` with asset file, photographer/license/consent, visual role, page uses, alt text, image rendition sizes. Never claim stock subjects or a clinical scene represent real patients, doctors or premises.

## E. Sitewide signature interactions (deliver at least **8 distinct mechanisms or functions**, not 8 fade-ins)

1. **Cover → atlas editorial transition.** Not a generic headline fade: a cinematic but accessible visual handoff between doctor/practice introduction, service identity and concern discovery; real content readable throughout.
2. **Exploration compass/navigation.** A refined chapter index reflecting current location, on-page discovery previews, useful context and direct appointment access. Mobile has a custom touch composition, not a squeezed desktop mega-menu.
3. **Concern atlas.** Six verified concern paths; selection changes imagery, typography and useful information; no diagnosing. Keyboard, pointer, touch and no-JS paths.
4. **Descending *treatment* folio.** Return five or more verified *treatment/concern categories* if CMS content supports them. The current Care Edition's four general-purpose doorways are not a substitute. Scroll-reversible, paced, overlapping sheets with an intentional final exhibition composition and true linked destinations. Pause, reduced motion, mobile scroll snap.
5. **Tactile treatment exhibition.** More varied images and physical-feeling drag/hover/focus states; click-safe and accessible previous/next and progress controls.
6. **Care pathway narrative.** Five genuine consultation/planning stages, each with a distinct visual payoff; avoid fake personalization or clinical recommendations. Works without sticky pinning.
7. **Doctor editorial journey.** A source-backed profile scene that moves from biography to genuine qualifications and care philosophy; no fabricated credentials/timeline.
8. **Clinical article reading system.** Reading progress, active contents, in-line high-value context links, optional disclosure explainer, related-cause links; use existing published text, do not insert generic medical advice.
9. **Treatment-detail visual education.** Topical image/chapter interplay, visual hierarchy of indications/limitations/aftercare *only if actual clinical content supports it*. User can navigate without animation.
10. **Branch discovery and directions.** Distinct branch context, verified photos and practical visit information; seamless switch retaining accessibility and visible routes; no fake clinic photos/maps.
11. **Consultation request craft.** Elegant focus/errors/confirmation states; the request must never imply a confirmed appointment or actual sent message unless it was sent.
12. **Journal discovery.** Varied image-led editorial reading, active topic navigation and meaningful related content previews.

**Prioritize 1–6 + 8–9 first**; the others follow across page families. Do not spread unfinished polish thinly across all 96 pages. Implement at template-family level for long-term CMS maintainability.

## F. Execution plan — substantial end-to-end implementation, not another hero-only gate

### Sprint 0: evidence recovery and preservation
- Git/worktree audit; safe checkpoint; inspect current Care vs Signature vs richness screenshots and video; verify route controls and baseline results.
- Reproduce contrast fix; audit release findings; baseline accessibility and performance.
- Deliver `docs/BASELINE_AND_GAPS.md` with file/route ownership and **exact changes needed**.

### Sprint 1: asset system + visual direction proof
- Production-appropriate image and graphic asset research (not reference-only moodboard) with licences.
- Produce real desktop/mobile editorial composition prototypes for 3 scenes: opening, concern atlas, treatment folio. At least **two different meaningful layouts** tested on identical content; choose one by real screenshot critique.
- Implement one original icon/control set and a repeatable dynamic chapter/detail treatment.
- Do not stop at documentation: ship functioning rendered pages and tests.

### Sprint 2: complete flagship homepage
- Rebuild/recompose **all existing chapters** to the selected system. Restore richer treatment folios and distinct photography, doctor/care/editorial scenes and well-designed branch/conversion close.
- Add exact visual transitions described above, including scroll and interactive states, without a new heavyweight runtime by default.
- Record long continuous desktop/mobile walkthroughs and before/after stills per chapter. Fix obvious weak sections; preserve functioning feature flags.

### Sprint 3: comprehensive inner-page families
- Doctor profile, 52-treatment detail family, treatment directory, concern guide family, journal index/articles, both branches, consultation/contact, About/utility and 404/search. Each has **at least one purposeful interaction** and distinctive composition within the same system.
- Preserve all published Wagtail content, URL slugs, SEO head, semantic content and media rights. No fabricated degrees, years, prices, ratings, results or procedures.
- Demonstrate real journeys: homepage→atlas→guide→treatment→request; doctor→treatment→consultation; article→related concern→clinic; branch→directions/call.

### Sprint 4: flagship QA + independent art direction
- Visually inspect 1920, 1440, 1280, 768, 390, 375 and 320 widths on representative routes, both colour preferences and reduced motion.
- Evaluate on a real browser, not image-only. Run Playwright, Axe, Django tests, Vite build, media rights checks, Wagtail editor smoke tests, SEO sitemap/canonical checks, image load/broken-link sweep.
- Track lab CWV (LCP <=2.5s mobile target, CLS <=0.1), image transfer/JS size, scroll frame timing and static fallback. Do not claim field INP from synthetic tests.
- Fix only measured issues, but do not remove the approved creative work just to artificially improve a score.

### Sprint 5: local review package and owner creative approval
- Deliver `audit-artifacts/aastha-studio-cut-review.zip`, with full desktop/mobile screenshots, side-by-side baseline comparisons, annotated **reference-to-implementation matrix**, 90-second authentic scroll film, short per-interaction recordings, all representative inner pages, asset rights ledger, tests and performance evidence.
- Include a working localhost URL with restart instructions independent of agent session, exact branch/commit and known exceptions. Commit only source and safe documentation locally.
- **STOP before staging, push, production or default renderer promotion.** No automatic publication.

## G. Acceptance criteria — observable changes, not feature claims

The next delivery fails the creative gate if:
- It introduces **zero** newly authorized assets or original designed visuals and relies on the same portrait and three skin macros throughout.
- It delivers another simple text/portrait hero while describing it as 'cinematic' without a genuinely different composition or handoff.
- It stops after the homepage while representing the project as sitewide transformation.
- It replaces the treatment folio with merely guide/doctor/location navigation destinations.
- It installs libraries but cannot point to a specific better interaction and source file.
- It repeats the same tinted panel, centered sans headline, plain grid and generic arrow throughout.
- It claims originality from test pass counts, lint scores or self-reviewed prose rather than before/after browser evidence.

The delivery is **eligible for visual approval** when:
- At least **six meaningful reference-inspired improvements** are visually demonstrated and traced to routes/source and tests; at least three visibly change scene composition.
- At least **eight distinct useful interaction mechanisms** are present across the complete site, with keyboard/touch/reduced-motion/no-JS behavior documented.
- The site includes a curated, well-labelled, relevant media system with newly cleared assets or explicitly documented unresolved shot gaps; no misleading clinical imagery.
- Homepage and all major inner-page families look *designed*, not merely restyled; important links and medical questions are easier to discover.
- Existing medical content, Wagtail editor functions, public URLs, page metadata and consultation semantics are intact.
- The user can open one complete **before/after gallery** and independently judge the visual difference.

## H. Codex task kickoff — use in the EXISTING local project

> I am rejecting the previous Care Edition as a final creative implementation: it was a responsible, fast homepage candidate but did not meaningfully incorporate the breadth of design and interaction references I supplied, nor transform my inner pages. Do **not** discard it. Read `AASTHA_2_0_CREATIVE_IMPLEMENTATION_RESET.md` in full and use it as the controlling creative implementation contract. Verify both local worktrees and current Git state, preserve all prior variants and the gallery contrast fix, then perform Sprints 0–5 above. Do real design and code across the complete existing Wagtail site, with a traceable reference-to-implementation matrix and actual improved visual assets, significant layout variation, an elevated treatment folio and page-specific interactions. Use the independent research board and supplied references individually; adapt or explicitly reject each with reasons. Keep Django/Wagtail and Motion as the foundation, test advanced libraries only for a specific measurable scene, and do not build a disconnected React site. Deliver real before/after screenshots, interactive recordings, rich mobile/desktop page-family previews and robust QA. Save verified local commits; no push, deployment or production changes. Do not stop at another hero-only gate. Continue until the complete local sitewide prototype and its review package exist, then stop for owner approval.

