# AASTHA 2.0 — MASTER CREATIVE REFERENCE LIBRARY
### Websites · Skills · GitHub repositories · Motion tools · Design directories · Source packs

**Prepared:** 7 November 2026  
**Purpose:** Codex implementation companion to `AASTHA_2_0_CODEX_COMPLETE_CREATIVE_BUILD.md` and `AASTHA_2_0_CREATIVE_IMPLEMENTATION_RESET.md`.  
**Existing stack:** Django / Wagtail / Vite / Motion; no migration implied.  
**Use:** Save this file as `docs/AASTHA_MASTER_REFERENCE_LIBRARY.md` in the **existing** project, then give Codex the add-on prompt in Section 12 (or the companion file).

> **Important:** This is a *reference directory*, not a requirement to install everything or copy designs. The objective is an original, production-capable, medically credible Aastha website. A source counts as **used** only when a specific original adaptation appears in code and rendered evidence. All third-party imagery, icons, fonts and code have independent usage rights. Some entries were supplied in PDFs/screenshots or previous research rather than newly verified live. Review current documentation and licences before adoption.

## Contents
1. [How Codex must use this library](#1-how-codex-must-use-this-library)
2. [Primary and secondary websites](#2-primary-and-secondary-websites)
3. [Ten GetLayers design examples](#3-ten-getlayers-design-examples)
4. [Design-discovery websites and directories](#4-design-discovery-websites-and-directories)
5. [Agent skills, reviews and interaction examples](#5-agent-skills-reviews-and-interaction-examples)
6. [Animation, 3D, shader and framework repositories](#6-animation-3d-shader-and-framework-repositories)
7. [Framer components from Web Pack #3](#7-framer-components-from-web-pack-3)
8. [Notion collections and source packages](#8-notion-collections-and-source-packages)
9. [Aastha-specific adaptations to prototype](#9-aastha-specific-adaptations-to-prototype)
10. [Implementation matrix and verification contract](#10-implementation-matrix-and-verification-contract)
11. [Selective tool-install policy](#11-selective-tool-install-policy)
12. [Paste-ready Codex add-on prompt](#12-paste-ready-codex-add-on-prompt)

## 1. How Codex must use this library

**Read before modifying code:** existing `AGENTS.md`, the controlling master brief, Wagtail models, production flags, current screenshots and media-rights manifest. Verify separate sitewide-richness and Care worktrees; do not use outdated GitHub checkout in place of unpushed local commits.

**For each reference actually used:** open its desktop and mobile page (if accessible), capture a before/after or observed state, write one design principle, map it to an Aastha visitor task, implement an original version, and record the source file/route/visual proof. **If blocked, mark blocked.** The attached PDF author's claims about frameworks and effects are not direct independent browser verification.

**Creative hierarchy:** preserve real doctor-led medical accuracy and usability → establish bespoke visual direction → introduce purposeful image/media assets → choreograph 1–2 signature transitions → enrich every page family → test touch/keyboard/reduced motion/no-JS → measure performance → deliver a complete before/after review.

**Avoid:** disconnected React rewrite, bulk npm installs, fake clinic/patient/doctor imagery, unlicensed Pinterest screenshots, diagnosing interactions, fabricated results/reviews/years/prices, mandatory WebGL loaders, production push/deploy.

## 2. Primary and secondary websites
| Website | What to study | Aastha adaptation | Evidence / note |
|---|---|---|---|
| [Drink NIRO](https://www.allthingsniro.com/) | Cohesive brand-world staging, deliberate editorial pacing | Distinct Aastha visual motif; hero-to-atlas continuity | Primary; earlier research captured desktop; mobile incomplete |
| [All Things WTF](https://www.allthingswtf.com/) | Playful editorial discovery, unusual navigation | Patient-friendly chapter compass and treatment exploration | Primary; interaction details partially observed |
| [Original Aastha concept](https://aastha-editorial-concept-preview.onrender.com/) | Owned baseline: service marquee, route finder, drag rail, progress, reveal story | Restore/polish proven working behavior and beat the original visually | Primary; previous visual/source evidence |
| [Bencho](https://bencho.dev/) | Tactile demos: pressure, drag, press and selected-state feedback | Buttons, concern selector, treatment rail; no React copy-paste | Primary; prior research captured partial behavior |
| [Iconly Pro](https://iconly.pro/) | Consistent icon geometry and state variants | Original small Aastha icon language, with asset licences checked | Primary for icons; product terms apply |
| [Rishi Thakor](https://therishithakor.com/home) | Doorway-style chapter discovery, portfolio biography and expressive labels | Doctor-profile editorial entrance and verified story sections | Primary; earlier captured selected interaction |
| [Klime Studio avatar article](https://klimestudio.notion.site/Custom-App-Avatars-The-Full-Build-3d130c0ebb3a816fb34ad4da47a90ddb?pvs=149) | Procedural SVG/visual state design; source access varied | Non-human illustration or explicit control states; never fake patients | Access limited; recheck; NOT synthetic doctor avatars |
| [Chande Bootcamp](https://chandebootcamp.com/) | Asymmetric magazine, handmade collage, dynamic imagery | Journal and doctor monograph with licensed real media | Web Pack #2; earlier research limited mobile |
| [Why Zero University](https://why.zero.university/) | Interactive progression with a clear visual beginning and resolution | Care narrative/atlas cause-and-effect, no required drawing gate | Web Pack #2; full 3D traversal not verified |
| [Son Daven](https://sondaven.com/en/) | Cinematic cropping, editorial pacing, film-like chapter transition | Real clinic documentary/photo transitions | Web Pack #2; shader claims from PDF only |
| [Justin Jefferson / Jjettas](https://jjettas.com/) | Stack/spread/throw card motion, holographic materials, 3D product | Treatment folios with true depth, settle/reverse behavior | Web Pack #3 p3; site techniques described by pack |
| [Agrumea Farm](https://www.agrumeafarm.it/) | Warm editorial type and physically-present interactive 3D objects | Optional approved clinic instrument still-life or simple model-viewer study | Web Pack #3 p4; avoid invented medical devices |
| [Edolus](https://edolus.com/) | One camera-like journey joining scenes, spatial visual continuity | Hero→marquee→atlas and care chapter transitions | Web Pack #3 p5; no need for full game engine |
| [Obys](https://obys.agency/) | High-impact typographic choreography, visual editing | An authored high-energy/calm rhythm | Secondary; avoid prolonged loader |
| [REJOUICE](https://www.rejouice.com/) | Overscale brand marks and media-led transitions | Hero and chapter break visual quality | Secondary; use original graphics |
| [Ffern](https://ffern.co/) | Seasonal tactile photography and editorial authenticity | Skin detail/still-life photographic direction | Secondary; moodboard only |
| [Aesop](https://www.aesop.com/) | Disciplined product/typographic art direction | Visual editing, captions, restrained palette | Secondary; no copying campaign imagery |
| [Typology](https://www.typology.com/) | Beautiful clinical/beauty product explanation | Accurate treatment guidance and media composition | Secondary; do not mimic product claims |
| [Kinfolk](https://www.kinfolk.com/) | Readable magazine storytelling | Long-form journal layout | Secondary |
| [The Gentlewoman](https://thegentlewoman.co.uk/) | Modern portraiture and selective typography | Editorial doctor-profile photo composition | Secondary |
| [Augustinus Bader](https://augustinusbader.com/) | Clinical beauty storytelling and imagery | Only adaptable clean visual framing, not efficacy claims | Secondary |
| [Textura Agency](https://textura.agency/) | Compact black/white design presentation shown in supplied screenshot | Information hierarchy study, not a homepage clone | Screenshot source; live site not independently audited |

## 3. Ten GetLayers design examples
| Concept | What to study | Aastha-specific idea |
|---|---|---|
| [Auralis](https://getlayers.ai/layer/auralis) | Editorial light luxury concept | Hero composition or layout variation |
| [Brewns](https://getlayers.ai/layer/brewns) | Typography and packaging-led rhythm | Distinctive title / small details |
| [Codescan](https://getlayers.ai/layer/codescan) | Technical information rhythm | Diagnostic information presentation without false medical claims |
| [Dantora](https://getlayers.ai/layer/dantora) | Image-trail, medical-style composition | Care page overlapping media planes; avoid decorative DNA |
| [Evolve](https://getlayers.ai/layer/evolve) | Continuous 3D figure and data motion | Spatial continuity lesson only; no synthetic doctor |
| [Kumo](https://getlayers.ai/layer/kumo) | One environment connecting chapters | Related treatment chapter transitions |
| [Flora](https://getlayers.ai/layer/flora) | Organic form-led scroll continuity | Five-stage care story rhythm |
| [Longplay](https://getlayers.ai/layer/longplay) | Calm atmospheric editorial media | Quiet reading interlude |
| [Aerra](https://getlayers.ai/layer/aerra) | Architectural scene and changing viewpoint | Actual branch photo identity |
| [Artefakt](https://getlayers.ai/layer/artefakt) | Travelling visual protagonist and scale contrast | Treatment folio persistent object motif |

These **ten names** come from the supplied GetLayers screenshots. Page content can change. Test each actual URL; adapt only relevant compositional principles. No generated prompt/theme is an authorized Aastha asset.

## 4. Design-discovery websites and directories
| Source | Role | How to use safely |
|---|---|---|
| [Modulify](https://modulify.ai/) | AI website builder | Reference/research only; keep Wagtail |
| [Landdding](https://landdding.com/) | Landing/design gallery | Look for actual designers; no cloned template |
| [Motionin](https://motionin.design/) | Animated scene inspiration | Accessible image choreography reference |
| [Wonderlist](https://wonderlist.design/) | Curated Figma design library | Reference only; licensing varies |
| [Iconly.design](https://iconly.design/) | Icon design archive (different from Iconly.pro) | Icon inspiration, no reuse of branded graphics |
| [Fontinlogo](https://fontinlogo.com/) | Type/font provenance research | Check original font licence separately |
| [On.Design](https://on.design/) | Design community | Earlier research encountered sign-in |
| [Godly](https://godly.website/) | Award design inspiration | Earlier research redirected to Recent; do not double count |
| [Recent](https://recent.design/) | Design and motion discovery | Find detailed movement references |
| [60fps.design](https://60fps.design/) | Mobile interaction samples | Mobile states, feedback timing |
| [Footer.design](https://footer.design/) | Footer composition examples | Outstanding useful Aastha ending |
| [Backgrounds Supply](https://backgrounds.supply/) | Background texture gallery | Research-only; avoid generic AI backdrops |
| [Are.na](https://www.are.na/) | Visual research collections | Optional manually curated moodboard only |

## 5. Agent skills, reviews and interaction examples
| Skill / resource | Capability | Decision / scope |
|---|---|---|
| [Taste Skill](https://github.com/Leonxlnx/taste-skill) | Agent art direction, visual audit, design variance | Review/design critique; inspect skill variants before choosing |
| [Impeccable](https://github.com/pbakaus/impeccable) | Visual critique, layout, typographic and interaction polish | Core review gate; avoid preset-theme shortcut |
| [Hallmark](https://github.com/Nutlope/hallmark) | Anti-template and craft quality checks | Core test/critique; rendered output still decisive |
| [Frontend Design](https://github.com/anthropics/skills/tree/main/skills/frontend-design) | Original frontend composition | Art-direction skill, not a runtime library |
| [Benji Taylor Stageshow](https://github.com/benjitaylor/skills/tree/main/stageshow) | Framing, still-first composition, filmed motion critique | Use skill; React kit not shipped as clinic UI |
| [Emil Kowalski Skills](https://github.com/emilkowalski/skills) | Animation review, detail craft | Audit timing/easing/reduced motion |
| [GSAP Skills — Official](https://github.com/greensock/gsap-skills) | Correct GSAP timelines, ScrollTrigger, Flip, performance | Use if running GSAP comparison; install skill not runtime |
| [Vercel Web Design Guidelines](https://github.com/vercel-labs/agent-skills) | Usability/accessibility best practices | Cross-check real implementation |
| [Unslop](https://github.com/heydamir/unslop) | Visual identity and avoiding AI-template patterns | Review-only; inspect source/attribution |
| [Playwright CLI](https://github.com/microsoft/playwright-cli) | Agent-driven browser interaction and screenshots | Use existing Playwright first; no redundant install |
| [Playwright MCP](https://github.com/microsoft/playwright-mcp) | Browser inspection via MCP | Optional if not already available |
| [Transitions.dev](https://github.com/Jakubantalik/transitions.dev) | Portable transitions and states | Reference specific free transitions; verify licensing |
| [Design Extract / Designlang](https://github.com/Manavarya09/design-extract) | Inspect design tokens/layout structure | Measure references; no proprietary source cloning |
| [React Bits](https://github.com/DavidHDev/react-bits) | Animated UI component examples (React) | Reference-only for Wagtail; check Commons-Clause terms |
| [Magic UI](https://github.com/magicuidesign/magicui) | Animated React component library | Reference-only; no wholesale React adoption |
| [shadcn/ui](https://github.com/shadcn-ui/ui) | Composition and accessible UI patterns | Use patterns, not a new app architecture |
| [Motion](https://motion.dev/) | Existing Motion 13.4 interaction runtime | Default runtime; preserve and benchmark |

Skills are instructions for agents, not proof of actual implemented quality. Start with the ones already installed. The current Taste Skill repository has multiple variants; select deliberately and do not enforce incompatible blanket stylistic prohibitions. GSAP skills are not the GSAP runtime; Stageshow is a React illustration kit, not functional clinic software.

## 6. Animation, 3D, shader and framework repositories
| Repository / package | What it does | Aastha decision |
|---|---|---|
| [GSAP / ScrollTrigger](https://github.com/greensock/GSAP) | Coordinated timelines, draggable/Flip, scrub and pin | Prototype one complex folio if Motion falls short |
| [Lenis](https://github.com/darkroomengineering/lenis) | Smooth scrolling | Only if measured benefit without breaking native behavior |
| [Three.js](https://github.com/mrdoob/three.js) | Native WebGL 3D | Only with approved clinical/brand scene and budget |
| [Vanta](https://github.com/tengbao/vanta) | Premade WebGL backgrounds | Avoid by default: generic, perpetual GPU cost |
| [React Three Fiber](https://github.com/pmndrs/react-three-fiber) | React renderer for Three.js | Not native to Wagtail; research-only |
| [Drei](https://github.com/pmndrs/drei) | Helpers for React Three Fiber | Only if approved R3F prototype exists |
| [R3F Scroll Rig](https://github.com/14islands/r3f-scroll-rig) | Scroll-coordinated React 3D | Not now; React and GPU overhead |
| [CurtainsJS](https://github.com/martinlaxenaire/curtainsjs) | WebGL planes/shaders over HTML media | Optional benchmark for non-clinical illustrative media |
| [OGL](https://github.com/oframe/ogl) | Lightweight custom WebGL | Research only until justified scene |
| [Postprocessing](https://github.com/pmndrs/postprocessing) | Bloom, depth-of-field and rendering effects | Not default for medical content |
| [Barba](https://github.com/barbajs/barba) | AJAX/page transitions | Avoid initially; Wagtail navigation/history/form risk |
| [Aniso](https://github.com/darkroomengineering/aniso) | ASCII image-art tool | Optional production of original artwork, never clinical evidence |
| [pokemon-cards-css](https://github.com/simeydotme/pokemon-cards-css) | CSS foil, transform and material effects | Borrow restraint/physicality in folios; never Pokemon art |
| [model-viewer](https://github.com/google/model-viewer) | Embed and rotate a GLB model without whole React app | Prototype only if verified approved object model |
| [Next.js](https://github.com/vercel/next.js) | Reference site architecture | DO NOT migrate CMS |
| [next-sanity](https://github.com/sanity-io/next-sanity) | Next + Sanity CMS integration | Not applicable: existing Wagtail |
| [Nuxt](https://github.com/nuxt/nuxt) | Reference site architecture | Not applicable: existing Django/Wagtail |
| [TresJS](https://github.com/Tresjs/tres) | Vue renderer for Three | Not applicable unless separate approved study |
| [PlayCanvas Engine](https://github.com/playcanvas/engine) | Game-engine-like 3D scenes | Not justified by current medical site |
| [PlayCanvas Editor](https://github.com/playcanvas/editor) | Visual editor for PlayCanvas 3D | Research-only |
| [PlayCanvas React](https://github.com/playcanvas/react) | React wrapper for PlayCanvas | Not appropriate for Wagtail foundation |

Lists preserve the full **17-repository Web Pack #3** map and the **10-repository Web Pack #2** map, with overlaps deduplicated. The PDF’s suggested Next/Nuxt/Sanity setup should **not** be applied to this Wagtail project. Some effects need separate licence review for code/assets/models. Especially avoid misleading clinical visuals.

## 7. Framer components from Web Pack #3
| Component | Animation principle | How to apply in Wagtail |
|---|---|---|
| [3D Viewer — 584.studio](https://www.framer.com/marketplace/components/3d-viewer/) | Spinning GLB model | Study equivalent model-viewer prototype if useful |
| [Scroll Zoom Reveal — Elephanta Agency](https://www.framer.com/marketplace/components/scroll-zoom-reveal/) | Scroll-driven image zoom | Adapt in native Motion/GSAP, no Framer |
| [Reveal Text — Kaniyan Ahmad](https://www.framer.com/marketplace/components/reveal-text/) | Words reveal on scroll | Use sparingly in headlines, accessible static text |
| [Sticky Scroll — Framer](https://www.framer.com/marketplace/components/sticky-scroll/) | Pinned image with changing features | Care chapters/doctor story with no-JS fallback |
| [Lenis — Framer wrapper](https://www.framer.com/marketplace/components/lenis/) | Smooth scroll in Framer | Reference only; no Framer migration |

The PDF labels these Framer Marketplace components free **as of its November 2026 publication**; verify availability and licence again. These are **interaction references**, not things to paste into the current Django site.

## 8. Notion collections and source packages
| Notion source | What it may contain | Access status |
|---|---|---|
| [Creative sites PT 19 — user Notion](https://app.notion.com/p/Creative-sites-PT-19-3e9aeb385d3a801e9bc8e766899825e9?source=copy_link) | Additional curated reference list | Notion fetch returned NOT_FOUND in this session; do not claim contents were read |
| [Klime Studio avatars — Notion](https://klimestudio.notion.site/Custom-App-Avatars-The-Full-Build-3d130c0ebb3a816fb34ad4da47a90ddb?pvs=149) | Asset-state tutorial | Earlier research partially summarized; re-open in interactive browser |

### Local supplied source files Codex should keep together

| File / evidence | Contents and why it matters |
|---|---|
| `AASTHA_2_0_CODEX_COMPLETE_CREATIVE_BUILD.md` | **Controlling implementation brief**; full scope, safety and acceptance criteria. |
| `AASTHA_2_0_CREATIVE_IMPLEMENTATION_RESET(1).md` | Earlier detailed reset: reference-to-code accountability, media rights, 8+ useful mechanisms, full-page families. |
| `Aastha-Creative-Direction.md` | Prior first-hand visual research notes, blocked conditions, compatibility and licence caveats. Treat observed/cited behavior separately from inference. |
| `Codex-Implementation-Prompt.md` | Earlier research-board handoff; subordinate if conflicting with the latest master. |
| `Sanjai_Builds_WEB_02_Creative_Web_Repo_Pack(1).pdf` | **Web Pack #2 (8 pages)**: Chande, Why Zero, Son Daven; 10 repos and mapping. |
| `WEB_Pack_3.pdf` | **Web Pack #3 (8 pages)**: Justin Jefferson/Jjettas, Agrumea Farm, Edolus; 17 repo entries, five Framer components. |
| `contact(3).jpg` | Side-by-side Flagship, Richness and Care screenshots; key evidence of limited visual difference. |
| Four screenshots (GetLayers 2, resources 1, skills 1) | Exact design/example names and reference links consolidated above. |
| `sitewide-richness-review(2).zip`, `care-edition-review.zip` | Before/after source evidence; confirm source checkpoints, screen states and actual differences. |
| `Aastha-Creative-Review.zip` | Existing research artifact and visual evidence, not a replacement for inspecting live page behavior. |

### Source-status rule

Use one of: `live-observed`, `prior-research-observed`, `PDF-described`, `screenshot-listed`, `repo-readme-verified`, `blocked`, `unavailable`, `not-suitable`. Never collapse them all into “studied and used.” The Notion Creative sites PT 19 page returned `NOT_FOUND` through the currently connected account; request an export or browser access in the Codex environment instead of hallucinating its list.

## 9. Aastha-specific adaptations to prototype

| Reference principle | Aastha scene | Expected visual evidence | Visitor benefit |
|---|---|---|---|
| NIRO + Edolus continuity | Hero → marquee → atlas | Continuous scroll recording, distinct before/after full-stage composition | Immediate brand identity and discoverable next step |
| Jjettas card stack + CSS material craft | Five-plus descending treatment folios | Scroll forward/backwards, settled spread, tap/keyboard alternatives | Explore real treatment categories intuitively |
| Bencho + Iconly interaction precision | Book, WhatsApp, category selection, gallery controls | Actual hover/focus/touch/state specimens | Discoverable links and satisfying feedback |
| Agrumea materiality (not its jam jars) | Real verified treatment device/object or photogrammetry **if available** | Real model/asset provenance and fallback still | Honest context for procedures, not decorative claims |
| Chande + Kinfolk editorial photography | Doctor feature + journal + clinic stories | Reworked crop/layout with cleared photography | Human, credible care and readable content |
| Why Zero cause/effect | Concern atlas / five-stage care | User action produces relevant *informational* state | Navigates choices without diagnostic pretence |
| Son Daven + REJOUICE cinematography | Clinic/doctor interludes, image transitions | Documentary image-led recording | Credible sense of place |
| 60fps + Stageshow craft | Mobile navigation and state changes | 320/390px touch capture and reduced-motion still | Delight without loss of usability |
| Rishi biography/doorways | Physician profile | Actual verified facts, coherent story, accessible chapter navigation | Establish professional credibility |
| Footer.design | Site footer and final consultation | Better location/contact hierarchy and CTA | Clear completion and enquiry |

**At least 6** substantive, traceable source-informed improvements should reach live local previews; **at least 3** must significantly change scene composition. At least **8** distinct, visitor-useful interactions across homepage and inner-page families (not 8 fade-ins), subject to genuine visitor value. These are evidence targets, not permission to create filler.

## 10. Implementation matrix and verification contract

Use this row template in `docs/AASTHA_REFERENCE_TO_IMPLEMENTATION.md`:

| Reference / moment | Evidence and status | Original Aastha adaptation | User task | Route / template | Code file / commit | Desktop + mobile screenshot/video | Accessibility and performance result | Decision |
|---|---|---|---|---|---|---|---|---|
| `[source]` | `PDF-described` or `live-observed`; screenshot + timestamp | `[original design]` | `[patient task]` | `[real route]` | `[actual file/commit]` | `[review evidence]` | `[measured checks]` | `implemented / tested / rejected / blocked` |

**Required review package:** exact source branch, local preview/restart commands, old/new full desktop/mobile screenshots, a 90–120-second uninterrupted website tour, close-up motion recordings of signature moments, screen captures of doctor/concern/treatment/journal/branches/consultation pages, asset-rights manifest, performance/SEO/accessibility/CMS editor checks, known blockers. No remote push/deploy by default.

## 11. Selective tool-install policy

**Already in the working stack:** Django/Wagtail + Vite + Motion + local Playwright/browser scripts. Confirm installed versions and source before adding anything.

**Low-risk agent skills to consider (not all required):** `frontend-design`, `impeccable`, `hallmark`, `stageshow`, `gsap-skills`, Taste's `redesign-existing-projects` and/or `gpt-taste`. Read skill instructions and installer permissions first; do not install overlapping global hooks just to increase skill count.

**One comparative runtime experiment:** test the **existing Motion** folio against a scoped **GSAP ScrollTrigger/Flip** proof using the same approved CMS content. Choose measured accessibility, maintainability, reduced-motion, mobile scroll and smoothness—not GitHub stars. Avoid Lenis initially; it alters scroll behavior. Don't add React, Nuxt, Next, Sanity, Vanta or PlayCanvas to the Wagtail app. `model-viewer` is an alternative only if a genuine licensed GLB serves an educational purpose.

**Permissions:** approval before paid subscriptions, rights purchases, uploading private images/patient data to third parties, new production services or deployment. Never use an inaccessible URL as proof of due diligence.

## 12. Paste-ready Codex add-on prompt

The full prompt is also in companion `AASTHA_REFERENCE_ADDON_PROMPT.md`.

```text
# AASTHA 2.0 — ADD-ON PROMPT: REFERENCE LIBRARY ENFORCEMENT

You already have the controlling implementation directive `docs/AASTHA_2_0_CODEX_COMPLETE_CREATIVE_BUILD.md`. Read it first, together with `docs/AASTHA_MASTER_REFERENCE_LIBRARY.md`. This new library is **the comprehensive reference index**, not a competing design brief. Its websites, agent skills, repositories, two PDF packs, screenshots and Notion links must be individually accounted for. Do not merely acknowledge the URLs or install their packages.

1. **Verify the exact local source and preserve everything.** Inspect the original checkout and separate Care worktree, the current branch, `AGENTS.md`, latest CMS models, unpushed commits and untracked assets. Work on an isolated local branch/worktree; no destructive cleanup, push, deployment or database reset.
2. **Build the evidence ledger** `docs/AASTHA_REFERENCE_TO_IMPLEMENTATION.md`: each applicable source gets an evidence status (`live-observed`, `PDF-described`, `screenshot-listed`, `blocked`, etc.), 1–2 actual relevant visual principles, the selected ORIGINAL Aastha interpretation, visitor value, target route, file/commit and screenshot/recording proof. For inaccessible Notion pages, retry with authorized browser access or record the blocker—do not invent a list.
3. **Use the design and motion resources substantively.** Read the relevant skills (Taste variant, Impeccable, Hallmark, frontend-design, Stageshow, GSAP Skills) and apply concrete craft improvements. Run one isolated comparison of Motion vs GSAP ScrollTrigger/Flip for the descending **treatment** folio, using five or more verified CMS categories if available. Do not add broad runtime dependencies or a new React framework just because they appear in the library.
4. **Make the difference obvious.** Replace the near-identical split hero; introduce at least three meaningfully different full-scene compositions, a curated rights-cleared asset library and original graphics. Evolve the existing marquee, atlas, folio, treatment rail, doctor feature, five-stage care story, journal and clinic/consultation sections. Do not fabricate medical visuals, claims or photos.
5. **Finish the whole website.** Continue through major Wagtail template families: doctor, treatment and concern detail, directories, journal/articles, locations, booking/contact, About and utility pages. Provide purposeful page-specific interactions and highlighted high-value patient links, not a generic marquee or fade-up pasted everywhere.
6. **Prove the work in a real browser.** Capture desktop, tablet and mobile screenshot/video comparisons against Signature/Richness/Care, with working keyboard/touch/reduced-motion/no-JS alternatives. Test build, Django/Wagtail editor, clinical content, SEO, performance and accessibility. Respect the existing local performance baseline. Fix actual alignment, clipping and media problems.
7. **Complete the local review package** with source-to-implementation rows, real visuals, media rights, independent critique, exact Git SHA, working preview and restart instructions. Use local commits after working checkpoints. No production changes without separate owner authorization.

**Completion is NOT a larger plan or a report that says “used NIRO/GSAP”. Completion is a complete, visually differentiated, technically functional Wagtail site whose individual creative decisions can be traced to specific real references and inspected in the browser. Proceed through implementation rather than stopping at another hero-only gate.**

```

---
### Provenance / verification note

Compiled from (1) the user's screenshots, (2) uploaded Sanjai Builds WEB Packs #2 and #3, (3) the earlier Aastha creative-direction report and implementation-reset/master briefs, and (4) selected current GitHub README verification (GSAP skills, Stageshow, Taste Skill, React Three Fiber, CSS holo examples). Linked projects may change or disappear. **List entries are not certification of availability, rights, suitability or proof of actual Aastha implementation.**
