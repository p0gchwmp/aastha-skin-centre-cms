# AASTHA STUDIO V4 — Scene-by-Scene Art Direction & Multi-Agent Build Plan

**Status:** owner-design direction for the NEXT local iteration, not production authorization.  
**Source:** user-supplied Studio V3 review (`studio-v3-creative-tech-review.zip`) and Jammu scene screenshot.  
**Verified V3 local checkpoint from package:** `codex/aastha-studio-v3-creative-tech` at `83bd4324744ce36675c73d464b75e30b879bfac7`.  
**Working directory reported in review:** `C:\Projects\aastha-studio-v3-creative-tech`.  
**Review:** http://127.0.0.1:8033/ locally, if the server is running.  
**Absolute rule:** no push, deployment, live database changes, silent CMS fact corrections, unlicensed patient/clinic imagery or overwriting earlier versions.

## Core creative decision

**Do not make a new one-size-fits-all website theme.** Use Studio V3 as the base. The Karan Nagar / Paloura scene is our *reference implementation for thoughtfulness*, because its composition and interactions serve specific visitor needs. Give every meaningful scene on every page a bespoke creative brief, then implement reusable templates/components for page families.

'Individually designed' means individually researched, art-directed, storyboarded and tested—NOT copied scripts, inconsistent colours, or a handcrafted hardcoded file for every one of the 96 Wagtail pages.

Every scene ticket must document eight things:
1. **Visitor job:** what someone needs to learn or accomplish.
2. **Source truth:** existing published CMS content/approved source; identify missing data rather than invent.
3. **Visual concept:** one decisive composition, with deliberate graphic/photographic choice.
4. **Signature behavior:** one meaningful transition or interaction (or explicitly static, if that is best).
5. **Content priority:** what is prominent, secondary, linked, and when it is shown.
6. **Mobile adaptation:** a purpose-built layout, not a compressed desktop scene.
7. **Access and performance:** reduced motion, no-JS, keyboard, touch, contrast, image budgets.
8. **Proof:** named source files, before/after views at 1440 and 390, a state or motion clip, tests, and a brief critique.

### Priority 0 — Keep V3 safe and settle open facts
- Verify SHA, all linked worktrees, untracked evidence and review fixture; create a *new* V4 branch/worktree from the verified V3 commit.
- Preserve the reported 96 passing routes, original source metadata/schema, content records, doctor/branch truth and working booking flows.
- Resolve the underlying doctor-hours discrepancy **through a separate owner-authorized CMS review** before any production release. Do not silently rewrite source data.
- Retain the 6-treatment folio, Motion default, existing scoped OGL/GSAP choices and technical fallback behavior; do not add dependencies by default.
- Establish visual regression baselines and protect the current V3 preview.

## Homepage: individually art-directed scene backlog

| Scene | Visitor job and distinctive design brief | One purposeful interaction / visual cue | Notes |
|---|---|---|---|
| 01. Global header / navigation | Immediately orient and make concern/treatment/doctor/locations/booking paths obvious. Move beyond a plain menu, but not gimmicky. | An illustrated, well-structured route menu with a visible active journey and purposeful previews; accessible keyboard and touch. | Make current clinic/contact path never disappear. |
| 02. Cinematic cover | Establish a credible dermatologist-led Aastha identity, with actual portrait and a strong art-directed image/type relationship. | Choreographed opening into first discovery chapter, not a generic fade-in or another split hero. | Real portrait is low-resolution; avoid artificial doctor alterations. |
| 03. Kinetic service band | Reveal care categories and create an editorial bridge. | Elegantly animated, pausable typographic service strip with purposeful links and reduced-motion static state. | Avoid duplication with atlas. |
| 04. Skin atlas | Visitors can choose acne, pigmentation, hair, medical, laser and aesthetic topics without being diagnosed. | Selected concern transforms image/type/content relationship and exposes useful guide/treatment links; intuitive hover/focus/touch. | Retain meaningful six-category mapping. |
| 05. Descending treatment folio | Explain treatment *choices* in a memorable format, using actual CMS destinations. | Six sheets descend, spatially gather, reverse correctly; editorial previews with links. | Keep cards distinct, no repetitive Polaroid filler. |
| 06. Treatment exhibition | Browse treatment detail and compare subjects without losing context. | Click-safe draggable exhibition with polished prev/next, progress, image and copy change. | Avoid duplicate content from folio. |
| 07. 'How care works' journey | Understand assessment, discussion, suitability, plan and follow-up. | Scroll-linked narrative with stage-specific visual changes and short clinical explanations. | No claims of diagnosis or guaranteed outcomes. |
| 08. Doctor profile feature | Know who Dr. Cheena Langer is and what is verified about her practice. | A real portrait-led professional monograph, controlled reveal of sourced credentials/clinical focus. | No invented publications, claims, years or awards. |
| 09. Scope of care / specialty index | Understand medical vs procedural/aesthetic vs hair/laser services and find relevant destinations. | Visual taxonomy with active preview and contextual links, not a wall of identical cards. | Useful summaries grounded in CMS. |
| 10. Skin journal | Find substantive medical education and relevant next reading. | Distinct topic-specific editorial covers, article fan or transition where useful. | Existing repetitive question/book motifs need attention. |
| 11. **Two-clinic Jammu scene (benchmark)** | Choose branch, compare hours, see real address, directions, contact and consultation request. | Existing side-by-side branch dossiers, animated selection and compare state. | **Preserve** current success; improve only if evidence justifies. |
| 12. FAQs and final consultation | Resolve uncertainties, reach reception and understand that requests aren't confirmed bookings. | Accessible FAQ plus beautifully designed Call/WhatsApp/Request hierarchy and helpful close. | No automatic booking claims. |
| 13. Footer, transitions, micro-cues | Retain orientation and brand continuity at the bottom and between scenes. | Section-specific cues, progress if useful, tasteful motion, not generic section-number badges everywhere. | Audit icons, microcopy, spacing and contrast. |

## Inner-page families: each also gets individual scene briefs

| Family | Design the opening | Design the middle / interaction | Design the ending / action |
|---|---|---|---|
| Doctor profile | Authoritative editorial portrait + real qualifications, not a second generic hero. | Verified-focus index, sourced long-form professional content, optional selective CV expansion. | Relevant medical services + consultation + clinic context. |
| Treatment detail (52 published routes reported) | Topic-specific reading jacket, meaningful image/caption (not another repeated skin macro), readable clinical summary. | Active contents, key considerations / limitations from existing medically reviewed content, relevant image galleries, related guides. | Distinct treatment-specific CTA, assessment before procedure. |
| Condition guides | Visually distinguish condition education from a sales treatment page. | Clear question-based anchors, selected source-backed key points, related topics and navigable long-form content. | Helpful 'when to consult' (only sourced) and route links. |
| Treatments / concern directories | Rich, fast category discovery with an immediately useful search. | Interactive topic previews, filter-state transitions, relevance highlighting (not SEO stuffing), empty states. | Easy action to find deeper published pages. |
| Journal index | Actual feature-story composition with topic-driven art and strong hierarchy. | Reading previews and category exploration with a variety of meaningful sizes/frames. | 'Keep reading' flow / browse all; no fictitious posts. |
| Journal article | Beautiful long-form typography, genuine medical content/source attribution. | Progress/active ToC, image breaks, selective clinical takeaways and contextual reading links. | Other guides and clinic links, not generic conversion overload. |
| Clinic location pages | Actual branch identity, accurate address/hours, real imagery if provided. | Dossier with visit planning, comparison, directions/call/WhatsApp. | Route to consultation and neighbouring branch. |
| Booking/request | Form visible early, clear next steps and actual privacy content. | Thoughtful focus/error recovery, optional small nonhuman helper if genuinely useful (not a fake receptionist). | Explicit 'request prepared / reception must confirm' messaging; no external send in tests. |
| Contact/About | Strong purpose-specific openings, brand and visit information. | A restrained version of interaction language, no theatrical overdesign. | Direct practical actions. |
| Search/404/policies | Helpful and legible; each solves its specific task. | Strong search results, empty state and error recovery; policies mainly static/readable. | Useful routes to recover, not decorative filler. |

## Tool use: earn the dependency
- Treat **Motion 13.4** as baseline. Existing OGL scene and scoped GSAP Flip have been measured in V3; do not reinstall everything.
- **Bencho:** reference for tactile behavior and hierarchy; translate compatible patterns, do not add React wholesale.
- **Iconly:** study geometry and consistency; V3 has 14 original glyphs, so use licensed paid icon files only if explicitly acquired.
- **GSAP:** justified for specific complex choreography, not every scroll reveal. Compare with Motion at a shared scenario.
- **Lenis:** only if tested to improve an approved interaction without disrupting browser scrolling/sticky scenes.
- **ShaderGradient/R3F, PlayCanvas, Three.js, OGL, GLSL:** experiment in isolated lab; selected small OGL paper material is already implemented. Require meaningful visual return for GPU cost.
- **Avatar Lab:** upstream AGPL runtime was excluded; preserve three original nonhuman helper concepts. No avatars portraying staff, clinicians or diagnostic assistants.
- Keep Taste, Impeccable, Hallmark, Stageshow, frontend design and animation guidance as review aids, not automatic theme generators.
- New photos must be owner-approved or correctly licensed and relevant to what the page is claiming. Real branch photography remains the biggest asset gap.

## Multi-agent operating model

### Codex — Integration owner, primary writer
- Owns verified V4 candidate branch and overall architecture, Wagtail templates, data boundaries, tests, source commits and final review ZIP.
- Creates a scene manifest/ticket system from this brief; groups changes into independently reviewable batches, preserves existing release flags.
- Receives Antigravity scene prototypes and Grokbot asset/research briefs as proposals, not automatic changes.
- Reviews source diffs before manual cherry-pick or reconstruction; owns all merges. Do not let other agents write into this worktree.

### Antigravity — Section art direction and independent visual implementation
- Starts **read-only** from final committed V3 SHA; can separately prototype 1–2 approved scene tickets in a *new* Git worktree, with no production access.
- First assignment: homepage scope-of-care index and treatment page reading chapter. Second assignment: journal imagery/chapter treatments and doctor profile depth.
- Per scene deliver before/after captures, interaction clip, responsive states, changed files and focused checks; return small isolated branch/patch for Codex integration.
- Do NOT simultaneously alter the same templates and shared CSS that Codex is editing. Confirm file ownership before writing.

### Grokbot — Research and approved-asset curator (read-only)
- First assignment: a **scene-specific image and creative reference atlas** for treatment/article/doctor/clinics, with source and licensing provenance and suggested crops.
- Prepare a practical owner photography shot list, prioritizing real branch premises and a better physician environmental portrait.
- For each scene, collect 3 references, explain one visitor-benefiting interaction and one design anti-pattern. No production images without licence; no patient data/credentials.
- Return markdown/manifest and approved asset candidates to Codex; do not write source or push.

### ChatGPT + owner — Creative review and scope control
- Owner chooses which of two meaningful scene directions is better, without halting unrelated sections.
- ChatGPT evaluates actual desktop/mobile and motion evidence, prioritizes improvements, and writes precise correction tickets.
- Keep one single scene scoreboard; mark each: Proposed → Art-directed → Prototype → Browser-reviewed → Integrated → Verified → Owner accepted.

## Parallelism and file-ownership safeguards
1. Start all work from the exact V3 commit SHA; no copying uncommitted source between agents.
2. Codex uses the primary V4 branch. Antigravity uses *one independent Git worktree* for its assigned component(s). Grokbot has no source write access.
3. Codex owns global layout, header, routing, booking, CMS data models and build config. Antigravity initially edits only scoped scene files under a new namespace and test harness files it owns. Request explicit file ownership transfer before changing shared templates/CSS.
4. Provide separate local ports and separate databases; never point creative tests at hosted DBs.
5. Deliver small independent patches/commits, read-back/visual review, then Codex integrates selectively. No automatic merges or pushes.
6. Preserve original media/clinical material and untracked evidence. Do not silently reconcile doctor-hour fields; escalate to the owner for CMS verification.

## Execution in three disciplined rounds

### Round 1: Scene architecture, high-impact homepage
- Codex verifies safe V4 workspace; creates scene inventory/scoreboard and baseline screenshot/recording comparison.
- Codex refines cover → marquee → atlas and final CTA/button system, without deleting rich content.
- Antigravity separately prototypes scope-of-care/reading scene; Grokbot collects matching art direction/assets.
- Review 4–6 meaningful scenes, integrate only passing ones.

### Round 2: Remainder of homepage and clinic benchmark
- Refine folio, exhibition, care narrative, doctor, journal, FAQ/closing; preserve current strong clinic selector.
- Resolve image repetition and purposeful whitespace; each new scene must address a concrete visitor job.
- Check transition-to-transition rhythm so pages don't look like disconnected showcases.

### Round 3: Page families + whole-site acceptance
- Apply bespoke art direction to doctor, treatment, condition, directories, journal, article, clinic, contact, booking, search, utility families.
- Run browser journey, SEO, content preservation, focus/touch/reduced-motion and static fallback checks.
- Preserve baseline V3 reported targets: homepage mobile LCP 2.26s capable / 2.41s fallback and low CLS **as lab references**, and verify new V4 with comparable runs. No assertion of field performance.
- Produce `audit-artifacts/studio-v4-scene-review.zip` with scene scoreboard, before/after, interaction videos, source/rights mapping and actual SHA.
- No deployment until explicit owner approval.

## Scene acceptance contract (what 'finished' means)
A scene is not complete merely because it renders or passes Axe. It must (a) have a written and implemented creative idea, (b) offer clearer/pleasanter user comprehension or action, (c) be visibly stronger than its before capture, (d) work on 390 and 320px layouts, (e) keep content accessible in reduced-motion/no-JS modes, (f) pass focused tests and performance guardrails, and (g) provide source and video evidence. If no new element helps the visitor, retain the current design rather than adding filler.

## Kickoff for Codex

> Treat `AASTHA_STUDIO_V4_SCENE_BY_SCENE_PLAN.md` as the next local creative-development brief. Verify the protected V3 commit `83bd4324744ce36675c73d464b75e30b879bfac7` and create a new isolated V4 working branch/worktree. Start with a source-backed inventory of each meaningful homepage/inner-page section and a shared scene scoreboard. The Jammu branch-comparison scene is our standard for individualized art direction: each section needs a distinct visitor job, visual concept, meaningful interaction, mobile alternative, and measured evidence. Build and integrate the work in the three rounds described; coordinate with Antigravity (isolated scene prototypes only) and Grokbot (read-only asset/reference research only). Preserve 96 published routes, actual CMS content, medical facts, approved imagery, bookings/WhatsApp, SEO, reduced motion and the prior V3 prototype. Produce real before/after visuals and video per scene, independent creative critique, focused tests and a complete V4 review ZIP. No push, hosting, DNS or production changes. Do not restart research or invent an entirely new site; substantially and individually craft every real section of the existing experience.
