# Studio V4 — scene design register and scoreboard



Baseline `83bd4324744ce36675c73d464b75e30b879bfac7`; primary Codex branch `codex/aastha-studio-v4-scenes`. Created 2026-11-08T11:14:52.961151+00:00.



Reusable scene/page-family templates, not96hardcoded pages. Scene proof filenames are planned until actual captures/checks populate them.



## Current scoreboard



| ID | Scene | Round | State | Source |

|---|---|---|---|---|

| G01 | Route menu and controls | 1 | Prototype | `home/templates/home/studio_v4/header.html` |

| H02 | Cinematic cover | 1 | Prototype | `home/templates/home/studio_v4/scenes/cover.html` |

| H03 | Service bridge | 1 | Prototype | `home/templates/home/studio_v4/scenes/band.html` |

| H04 | Six-concern atlas | 1 | Prototype | `home/templates/home/studio_v4/scenes/atlas.html` |

| H05 | Descending treatment folio | 2 | Art-directed | `home/templates/home/studio_v4/homepage.html` |

| H06 | Treatment exhibition | 2 | Art-directed | `home/templates/home/studio_v4/homepage.html` |

| H07 | Five-stage care narrative | 2 | Art-directed | `home/templates/home/studio_v4/homepage.html` |

| H08 | Doctor feature | 2 | Art-directed | `home/templates/home/studio_v4/homepage.html` |

| H09 | Scope-of-care taxonomy | 2 | Art-directed | `home/templates/home/studio_v4/scenes/scope.html` |

| H10 | Homepage journal selection | 2 | Art-directed | `home/templates/home/studio_v4/scenes/journal.html` |

| H11 | Jammu two-clinic benchmark | 2 | Owner accepted | `home/templates/home/studio_v4/branches.html` |

| H12 | FAQ and consultation close | 2 | Art-directed | `home/templates/home/studio_v4/scenes/visit-close.html` |

| G13 | Footer and scene orientation | 2 | Art-directed | `home/templates/home/studio_v4/footer.html` |

| D01 | Doctor opening | 3 | Art-directed | `home/templates/home/studio_v4/doctor.html` |

| D02 | Professional depth | 3 | Art-directed | `home/templates/home/studio_v4/doctor.html` |

| D03 | Doctor visit context | 3 | Art-directed | `home/templates/home/studio_v4/doctor.html` |

| T01 | Treatment reading jacket | 3 | Art-directed | `home/templates/home/studio_v4/reading.html` |

| T02 | Treatment reading chapters | 3 | Art-directed | `home/templates/home/studio_v4/reading.html` |

| T03 | Clinical-result gallery | 3 | Art-directed | `home/templates/home/studio_v4/reading.html` |

| T04 | Treatment reading continuation | 3 | Art-directed | `home/templates/home/studio_v4/scenes/reading-close.html` |

| C01 | Condition education opening | 3 | Art-directed | `home/templates/home/studio_v4/reading.html` |

| C02 | Condition chapters | 3 | Art-directed | `home/templates/home/studio_v4/reading.html` |

| C03 | Condition continuation | 3 | Art-directed | `home/templates/home/studio_v4/scenes/reading-close.html` |

| I01 | Directory opening/search | 3 | Art-directed | `home/templates/home/studio_v4/directory.html` |

| I02 | Directory categories | 3 | Art-directed | `home/templates/home/studio_v4/directory.html` |

| I03 | Directory preview/empty | 3 | Art-directed | `home/templates/home/studio_v4/directory.html` |

| J01 | Journal feature | 3 | Art-directed | `home/templates/home/studio_v4/journal.html` |

| J02 | Journal archive | 3 | Art-directed | `home/templates/home/studio_v4/journal.html` |

| J03 | Journal next reading | 3 | Art-directed | `home/templates/home/studio_v4/scenes/reading-close.html` |

| A01 | Article jacket/reviewer | 3 | Art-directed | `home/templates/home/studio_v4/reading.html` |

| A02 | Article long read | 3 | Art-directed | `home/templates/home/studio_v4/reading.html` |

| A03 | Article continuation | 3 | Art-directed | `home/templates/home/studio_v4/scenes/reading-close.html` |

| L01 | Clinic identity/arrival | 3 | Art-directed | `home/templates/home/studio_v4/location.html` |

| L02 | Clinic comparison | 3 | Owner accepted | `home/templates/home/studio_v4/branches.html` |

| L03 | Visit preparation/directions | 3 | Art-directed | `home/templates/home/studio_v4/location.html` |

| B01 | Request opening | 3 | Art-directed | `home/templates/home/studio_v4/booking.html` |

| B02 | Fields/help/error recovery | 3 | Art-directed | `home/templates/home/studio_v4/booking.html` |

| B03 | Request preparation/result | 3 | Art-directed | `home/templates/home/studio_v4/booking.html` |

| X01 | Contact routes | 3 | Art-directed | `home/templates/home/studio_v4/contact.html` |

| X02 | About identity | 3 | Art-directed | `home/templates/home/studio_v4/utility.html` |

| X03 | About long-form/practice | 3 | Art-directed | `home/templates/home/studio_v4/utility.html` |

| S01 | Search task | 3 | Art-directed | `home/templates/home/studio_v4/search.html` |

| S02 | Results/empty | 3 | Art-directed | `home/templates/home/studio_v4/search.html` |

| S03 | 404 recovery | 3 | Art-directed | `home/templates/home/studio_v4/not_found.html` |

| U01 | Policies and supporting reads | 3 | Art-directed | `home/templates/home/studio_v4/utility.html` |

| U02 | Area information | 3 | Art-directed | `home/templates/home/studio_v4/utility.html` |

| U03 | Request-status utility | 3 | Art-directed | `home/templates/home/studio_v4/utility.html` |

| E01 | CMS builder/hybrid and missing media | 3 | Art-directed | `home/templates/home/studio_v4/page.html` |



## G01 — Route menu and controls



Visitor purpose: Choose a trustworthy route without losing reception.

Source truth and media: Published routes, verified doctor photo, SiteSettings contact. Approved genuine physician/clinical source only; editorial media labelled illustrative and traced in rights register. Real branch/environment photography remains owner requirement.

Composition: Native route desk: editorial destinations left, genuine optional preview right, contact rail beneath.

Interaction/static treatment: Focus/hover supplies destination context; Escape returns focus.

Content priority: Primary: Choose a trustworthy route without losing reception. Secondary: source context and genuine related destinations. No essential information hidden solely for decoration.

Mobile: Single-column touch destinations; preview text replaces desktop image.

Type/colour: Approved Bricolage/Manrope and content-role ink/paper/wine/sage/sand. Scene-specific scale/measure in header.html. No generic new theme.

Access/performance: Server-rendered real text/links;44px control intent, explicit focus and keyboard/touch parity; native/reduced/noJS treatment; near-view graphics only; preserve mobile LCP≤2.5s and CLS≤0.1 in comparable lab checks.

Proof/source: home/templates/home/studio_v4/header.html, frontend/src/studio-v4.js, home/static/css/studio-v4.css;1440/390 planned captures and named clip in JSON. Pending actual browser comparison; no pass claimed.



## H02 — Cinematic cover



Visitor purpose: Identify the actual dermatologist and start a useful path.

Source truth and media: Active approved Doctor.photo, owner-confirmed name/degree, existing approved welcome copy. Approved genuine physician/clinical source only; editorial media labelled illustrative and traced in rights register. Real branch/environment photography remains owner requirement.

Composition: Portrait-led publication spread: large upright type, full genuine photograph, separate qualification column and bounded material detail.

Interaction/static treatment: Finite native-scroll material handoff; opt-in light control on mobile.

Content priority: Primary: Identify the actual dermatologist and start a useful path. Secondary: source context and genuine related destinations. No essential information hidden solely for decoration.

Mobile: Name/introduction first, portrait beside qualification, then full-width action and small material strip.

Type/colour: Approved Bricolage/Manrope and content-role ink/paper/wine/sage/sand. Scene-specific scale/measure in scenes/cover.html. No generic new theme.

Access/performance: Server-rendered real text/links;44px control intent, explicit focus and keyboard/touch parity; native/reduced/noJS treatment; near-view graphics only; preserve mobile LCP≤2.5s and CLS≤0.1 in comparable lab checks.

Proof/source: home/templates/home/studio_v4/scenes/cover.html, frontend/src/studio-v4.js, home/static/css/studio-v4.css;1440/390 planned captures and named clip in JSON. Pending actual browser comparison; no pass claimed.



## H03 — Service bridge



Visitor purpose: Understand care categories and move directly to the index or clinics.

Source truth and media: Existing care names and actual directory/location destinations. Approved genuine physician/clinical source only; editorial media labelled illustrative and traced in rights register. Real branch/environment photography remains owner requirement.

Composition: Wine service ribbon above an open, linked pathway rail.

Interaction/static treatment: Slow moving type with native checkbox pause and global pause; links remain stationary.

Content priority: Primary: Understand care categories and move directly to the index or clinics. Secondary: source context and genuine related destinations. No essential information hidden solely for decoration.

Mobile: Wrapped link rail and smaller moving type; static wrap for reduced motion.

Type/colour: Approved Bricolage/Manrope and content-role ink/paper/wine/sage/sand. Scene-specific scale/measure in scenes/band.html. No generic new theme.

Access/performance: Server-rendered real text/links;44px control intent, explicit focus and keyboard/touch parity; native/reduced/noJS treatment; near-view graphics only; preserve mobile LCP≤2.5s and CLS≤0.1 in comparable lab checks.

Proof/source: home/templates/home/studio_v4/scenes/band.html, frontend/src/studio-v4.js, home/static/css/studio-v4.css;1440/390 planned captures and named clip in JSON. Pending actual browser comparison; no pass claimed.



## H04 — Six-concern atlas



Visitor purpose: Explore published concern information without diagnosis.

Source truth and media: editorial_flagship.CONCERNS, studio MEDIA, live treatment links and approved concern introductions. Approved genuine physician/clinical source only; editorial media labelled illustrative and traced in rights register. Real branch/environment photography remains owner requirement.

Composition: Concern index opens a two-page leaf: illustrative photo with honest caption, selected heading and direct reading routes.

Interaction/static treatment: Selection changes image, typography, reading links and contextual action together.

Content priority: Primary: Explore published concern information without diagnosis. Secondary: source context and genuine related destinations. No essential information hidden solely for decoration.

Mobile: Two-column word index above one image/reading stack; every category remains accessible without JS.

Type/colour: Approved Bricolage/Manrope and content-role ink/paper/wine/sage/sand. Scene-specific scale/measure in scenes/atlas.html. No generic new theme.

Access/performance: Server-rendered real text/links;44px control intent, explicit focus and keyboard/touch parity; native/reduced/noJS treatment; near-view graphics only; preserve mobile LCP≤2.5s and CLS≤0.1 in comparable lab checks.

Proof/source: home/templates/home/studio_v4/scenes/atlas.html, frontend/src/studio-v4.js, home/static/css/studio-v4.css;1440/390 planned captures and named clip in JSON. Pending actual browser comparison; no pass claimed.



## H05 — Descending treatment folio



Visitor purpose: Sample six concrete treatment guides.

Source truth and media: Exactly six existing CMS-linked folios; no suitability recommendations. Approved genuine physician/clinical source only; editorial media labelled illustrative and traced in rights register. Real branch/environment photography remains owner requirement.

Composition: Six distinct editorial sheets with topic-specific type/image/caption weights inside the preserved descent stage.

Interaction/static treatment: Keep Motion descent/gather/spread/reverse, query GSAP comparison, keyboard flat collection.

Content priority: Primary: Sample six concrete treatment guides. Secondary: source context and genuine related destinations. No essential information hidden solely for decoration.

Mobile: Readable native collection; no pinned choreography.

Type/colour: Approved Bricolage/Manrope and content-role ink/paper/wine/sage/sand. Scene-specific scale/measure in homepage.html. No generic new theme.

Access/performance: Server-rendered real text/links;44px control intent, explicit focus and keyboard/touch parity; native/reduced/noJS treatment; near-view graphics only; preserve mobile LCP≤2.5s and CLS≤0.1 in comparable lab checks.

Proof/source: home/templates/home/studio_v4/homepage.html, frontend/src/studio-v4.js, home/static/css/studio-v4.css;1440/390 planned captures and named clip in JSON. Pending actual browser comparison; no pass claimed.



## H06 — Treatment exhibition



Visitor purpose: Compare related reading paths while staying oriented.

Source truth and media: flagship_content.exhibitions title/label/pages and cleared editorial still lifes. Approved genuine physician/clinical source only; editorial media labelled illustrative and traced in rights register. Real branch/environment photography remains owner requirement.

Composition: Alternating wide detail and text-led exhibit; expose actual exhibit title, contextual guide group and visual progress.

Interaction/static treatment: Click-safe native drag/swipe, arrows, active exhibit title and position.

Content priority: Primary: Compare related reading paths while staying oriented. Secondary: source context and genuine related destinations. No essential information hidden solely for decoration.

Mobile: One clear exhibit per swipe with always-visible related links and previous/next.

Type/colour: Approved Bricolage/Manrope and content-role ink/paper/wine/sage/sand. Scene-specific scale/measure in homepage.html. No generic new theme.

Access/performance: Server-rendered real text/links;44px control intent, explicit focus and keyboard/touch parity; native/reduced/noJS treatment; near-view graphics only; preserve mobile LCP≤2.5s and CLS≤0.1 in comparable lab checks.

Proof/source: home/templates/home/studio_v4/homepage.html, frontend/src/studio-v4.js, home/static/css/studio-v4.css;1440/390 planned captures and named clip in JSON. Pending actual browser comparison; no pass claimed.



## H07 — Five-stage care narrative



Visitor purpose: Understand assessment, discussion, planning and review.

Source truth and media: Existing approved CARE labels/titles/paragraphs; no clinical copy removed. Approved genuine physician/clinical source only; editorial media labelled illustrative and traced in rights register. Real branch/environment photography remains owner requirement.

Composition: A consultation conversation ledger whose current stage gives a different visual emphasis and verb.

Interaction/static treatment: Scroll/anchor stage changes companion focus; direct native stage links, no fake medical result.

Content priority: Primary: Understand assessment, discussion, planning and review. Secondary: source context and genuine related destinations. No essential information hidden solely for decoration.

Mobile: Five short readable chapters with an inline stage compass; no sticky squeeze.

Type/colour: Approved Bricolage/Manrope and content-role ink/paper/wine/sage/sand. Scene-specific scale/measure in homepage.html. No generic new theme.

Access/performance: Server-rendered real text/links;44px control intent, explicit focus and keyboard/touch parity; native/reduced/noJS treatment; near-view graphics only; preserve mobile LCP≤2.5s and CLS≤0.1 in comparable lab checks.

Proof/source: home/templates/home/studio_v4/homepage.html, frontend/src/studio-v4.js, home/static/css/studio-v4.css;1440/390 planned captures and named clip in JSON. Pending actual browser comparison; no pass claimed.



## H08 — Doctor feature



Visitor purpose: Know who is responsible for care.

Source truth and media: Active Doctor.photo/short_bio and confirmed degree/specialty only. Approved genuine physician/clinical source only; editorial media labelled illustrative and traced in rights register. Real branch/environment photography remains owner requirement.

Composition: Authentic portrait monograph with qualification and source biography excerpt on separate reading planes.

Interaction/static treatment: Optional clinical-focus disclosure and real profile/consultation destinations.

Content priority: Primary: Know who is responsible for care. Secondary: source context and genuine related destinations. No essential information hidden solely for decoration.

Mobile: Portrait, identity and qualifications grouped before biography and action.

Type/colour: Approved Bricolage/Manrope and content-role ink/paper/wine/sage/sand. Scene-specific scale/measure in homepage.html. No generic new theme.

Access/performance: Server-rendered real text/links;44px control intent, explicit focus and keyboard/touch parity; native/reduced/noJS treatment; near-view graphics only; preserve mobile LCP≤2.5s and CLS≤0.1 in comparable lab checks.

Proof/source: home/templates/home/studio_v4/homepage.html, frontend/src/studio-v4.js, home/static/css/studio-v4.css;1440/390 planned captures and named clip in JSON. Pending actual browser comparison; no pass claimed.



## H09 — Scope-of-care taxonomy



Visitor purpose: Distinguish medical and procedural paths and find related published reading.

Source truth and media: content.medical/procedural and real published pages; Antigravity proposal independently reserved. Approved genuine physician/clinical source only; editorial media labelled illustrative and traced in rights register. Real branch/environment photography remains owner requirement.

Composition: Open taxonomy, not equal cards: grouped source links with one contextual preview and visible route counts from actual CMS.

Interaction/static treatment: Focus/selection updates only corresponding source preview; direct links always work.

Content priority: Primary: Distinguish medical and procedural paths and find related published reading. Secondary: source context and genuine related destinations. No essential information hidden solely for decoration.

Mobile: Native category disclosures with search/link priority, no hover dependency.

Type/colour: Approved Bricolage/Manrope and content-role ink/paper/wine/sage/sand. Scene-specific scale/measure in scenes/scope.html. No generic new theme.

Access/performance: Server-rendered real text/links;44px control intent, explicit focus and keyboard/touch parity; native/reduced/noJS treatment; near-view graphics only; preserve mobile LCP≤2.5s and CLS≤0.1 in comparable lab checks.

Proof/source: home/templates/home/studio_v4/scenes/scope.html, frontend/src/studio-v4.js, home/static/css/studio-v4.css;1440/390 planned captures and named clip in JSON. Pending actual browser comparison; no pass claimed.



## H10 — Homepage journal selection



Visitor purpose: Find relevant medical education.

Source truth and media: Live BlogPage titles/intros/order, licensed editorial assets; no fictitious articles. Approved genuine physician/clinical source only; editorial media labelled illustrative and traced in rights register. Real branch/environment photography remains owner requirement.

Composition: One featured topic and two differently sized topic-led covers; photographic and type-only treatments reflect actual titles.

Interaction/static treatment: Preview reveals source introduction; each cover/heading is a real article link.

Content priority: Primary: Find relevant medical education. Secondary: source context and genuine related destinations. No essential information hidden solely for decoration.

Mobile: One feature then compact reading rows with distinct media crops.

Type/colour: Approved Bricolage/Manrope and content-role ink/paper/wine/sage/sand. Scene-specific scale/measure in scenes/journal.html. No generic new theme.

Access/performance: Server-rendered real text/links;44px control intent, explicit focus and keyboard/touch parity; native/reduced/noJS treatment; near-view graphics only; preserve mobile LCP≤2.5s and CLS≤0.1 in comparable lab checks.

Proof/source: home/templates/home/studio_v4/scenes/journal.html, frontend/src/studio-v4.js, home/static/css/studio-v4.css;1440/390 planned captures and named clip in JSON. Pending actual browser comparison; no pass claimed.



## H11 — Jammu two-clinic benchmark



Visitor purpose: Select/compare branches and use practical arrival/contact actions.

Source truth and media: CMS address/map/phones plus explicit approved slot projection; stale source fields not rewritten. Approved genuine physician/clinical source only; editorial media labelled illustrative and traced in rights register. Real branch/environment photography remains owner requirement.

Composition: Preserve approved cream/leaf dossiers and sand selector composition.

Interaction/static treatment: Keep scoped Flip compare, copy feedback, real directions/call/WhatsApp/request.

Content priority: Primary: Select/compare branches and use practical arrival/contact actions. Secondary: source context and genuine related destinations. No essential information hidden solely for decoration.

Mobile: Keep selected quick actions and complete address/hours dossier, compare stacks.

Type/colour: Approved Bricolage/Manrope and content-role ink/paper/wine/sage/sand. Scene-specific scale/measure in branches.html. No generic new theme.

Access/performance: Retain approved clinic controls/slots and real media; no added runtime.

Proof/source: home/templates/home/studio_v4/branches.html, frontend/src/studio-v4.js, home/static/css/studio-v4.css;1440/390 planned captures and named clip in JSON. Pending actual browser comparison; no pass claimed.



## H12 — FAQ and consultation close



Visitor purpose: Resolve uncertainty and choose how to contact reception.

Source truth and media: Existing honest request FAQs, public phones and WhatsApp; no automatic appointment. Approved genuine physician/clinical source only; editorial media labelled illustrative and traced in rights register. Real branch/environment photography remains owner requirement.

Composition: Question-led close with one deliberate request action and separate Call/WhatsApp routes, not another generic giant slogan.

Interaction/static treatment: Native FAQ disclosures; context moves to actionable request, never confirmation.

Content priority: Primary: Resolve uncertainty and choose how to contact reception. Secondary: source context and genuine related destinations. No essential information hidden solely for decoration.

Mobile: Questions first, three distinct contact actions with sufficient touch targets.

Type/colour: Approved Bricolage/Manrope and content-role ink/paper/wine/sage/sand. Scene-specific scale/measure in scenes/visit-close.html. No generic new theme.

Access/performance: Server-rendered real text/links;44px control intent, explicit focus and keyboard/touch parity; native/reduced/noJS treatment; near-view graphics only; preserve mobile LCP≤2.5s and CLS≤0.1 in comparable lab checks.

Proof/source: home/templates/home/studio_v4/scenes/visit-close.html, frontend/src/studio-v4.js, home/static/css/studio-v4.css;1440/390 planned captures and named clip in JSON. Pending actual browser comparison; no pass claimed.



## G13 — Footer and scene orientation



Visitor purpose: Remain oriented and recover relevant destinations.

Source truth and media: Existing footer/policy/routes/credits and preserved edition selectors. Approved genuine physician/clinical source only; editorial media labelled illustrative and traced in rights register. Real branch/environment photography remains owner requirement.

Composition: A compact publication colophon: active route groups, genuine clinic contacts and quiet identity.

Interaction/static treatment: Return-to-start and contextual reading destinations; no universal animated badge.

Content priority: Primary: Remain oriented and recover relevant destinations. Secondary: source context and genuine related destinations. No essential information hidden solely for decoration.

Mobile: Grouped native disclosures for secondary material, practical contact remains visible.

Type/colour: Approved Bricolage/Manrope and content-role ink/paper/wine/sage/sand. Scene-specific scale/measure in footer.html. No generic new theme.

Access/performance: Server-rendered real text/links;44px control intent, explicit focus and keyboard/touch parity; native/reduced/noJS treatment; near-view graphics only; preserve mobile LCP≤2.5s and CLS≤0.1 in comparable lab checks.

Proof/source: home/templates/home/studio_v4/footer.html, frontend/src/studio-v4.js, home/static/css/studio-v4.css;1440/390 planned captures and named clip in JSON. Pending actual browser comparison; no pass claimed.



## D01 — Doctor opening



Visitor purpose: Recognize the real physician and verified qualifications.

Source truth and media: Doctor.photo/name/short_bio, owner-confirmed MD and specialty. Approved genuine physician/clinical source only; editorial media labelled illustrative and traced in rights register. Real branch/environment photography remains owner requirement.

Composition: Professional portrait publication with a genuine identity plate and explicit clinical context.

Interaction/static treatment: Deliberate static portrait; relevant chapter choices supply motion only on request.

Content priority: Primary: Recognize the real physician and verified qualifications. Secondary: source context and genuine related destinations. No essential information hidden solely for decoration.

Mobile: Qualification before photo and next chapter, no decoration behind degree.

Type/colour: Approved Bricolage/Manrope and content-role ink/paper/wine/sage/sand. Scene-specific scale/measure in doctor.html. No generic new theme.

Access/performance: Server-rendered real text/links;44px control intent, explicit focus and keyboard/touch parity; native/reduced/noJS treatment; near-view graphics only; preserve mobile LCP≤2.5s and CLS≤0.1 in comparable lab checks.

Proof/source: home/templates/home/studio_v4/doctor.html, frontend/src/studio-v4.js, home/static/css/studio-v4.css;1440/390 planned captures and named clip in JSON. Pending actual browser comparison; no pass claimed.



## D02 — Professional depth



Visitor purpose: Read verified background and clinical focus.

Source truth and media: Doctor.biography/areas_of_interest and real related treatment routes; Antigravity second proposal reserved. Approved genuine physician/clinical source only; editorial media labelled illustrative and traced in rights register. Real branch/environment photography remains owner requirement.

Composition: Long-form professional chapters with source-led focus routes and a restrained active compass.

Interaction/static treatment: Current chapter feedback; optional source biography disclosure without inventing CV claims.

Content priority: Primary: Read verified background and clinical focus. Secondary: source context and genuine related destinations. No essential information hidden solely for decoration.

Mobile: Stacked reading chapters; visible anchors, no narrow fixed sidebar.

Type/colour: Approved Bricolage/Manrope and content-role ink/paper/wine/sage/sand. Scene-specific scale/measure in doctor.html. No generic new theme.

Access/performance: Server-rendered real text/links;44px control intent, explicit focus and keyboard/touch parity; native/reduced/noJS treatment; near-view graphics only; preserve mobile LCP≤2.5s and CLS≤0.1 in comparable lab checks.

Proof/source: home/templates/home/studio_v4/doctor.html, frontend/src/studio-v4.js, home/static/css/studio-v4.css;1440/390 planned captures and named clip in JSON. Pending actual browser comparison; no pass claimed.



## D03 — Doctor visit context



Visitor purpose: Move from professional information to a real clinic request.

Source truth and media: Existing contact records and approved hours projection. Approved genuine physician/clinical source only; editorial media labelled illustrative and traced in rights register. Real branch/environment photography remains owner requirement.

Composition: Short bridge from clinical focus to the preserved two-clinic dossier.

Interaction/static treatment: Direct consultation and branch selection, no invented daily availability.

Content priority: Primary: Move from professional information to a real clinic request. Secondary: source context and genuine related destinations. No essential information hidden solely for decoration.

Mobile: Single clear request followed by complete branch context.

Type/colour: Approved Bricolage/Manrope and content-role ink/paper/wine/sage/sand. Scene-specific scale/measure in doctor.html. No generic new theme.

Access/performance: Server-rendered real text/links;44px control intent, explicit focus and keyboard/touch parity; native/reduced/noJS treatment; near-view graphics only; preserve mobile LCP≤2.5s and CLS≤0.1 in comparable lab checks.

Proof/source: home/templates/home/studio_v4/doctor.html, frontend/src/studio-v4.js, home/static/css/studio-v4.css;1440/390 planned captures and named clip in JSON. Pending actual browser comparison; no pass claimed.



## T01 — Treatment reading jacket



Visitor purpose: Understand the actual treatment topic before deciding to read or consult.

Source truth and media: page.title/introduction, published ToC, rights-cleared editorial topic mapping. Approved genuine physician/clinical source only; editorial media labelled illustrative and traced in rights register. Real branch/environment photography remains owner requirement.

Composition: Topic-specific title/image/typographic jacket with source opening chapters; no generic book graphic.

Interaction/static treatment: Natural chapter navigation; artwork static and honestly illustrative.

Content priority: Primary: Understand the actual treatment topic before deciding to read or consult. Secondary: source context and genuine related destinations. No essential information hidden solely for decoration.

Mobile: Compact title, approved intro, direct assessment/read action; no giant art before useful copy.

Type/colour: Approved Bricolage/Manrope and content-role ink/paper/wine/sage/sand. Scene-specific scale/measure in reading.html. No generic new theme.

Access/performance: Server-rendered real text/links;44px control intent, explicit focus and keyboard/touch parity; native/reduced/noJS treatment; near-view graphics only; preserve mobile LCP≤2.5s and CLS≤0.1 in comparable lab checks.

Proof/source: home/templates/home/studio_v4/reading.html, frontend/src/studio-v4.js, home/static/css/studio-v4.css;1440/390 planned captures and named clip in JSON. Pending actual browser comparison; no pass claimed.



## T02 — Treatment reading chapters



Visitor purpose: Read indications, limitations and clinical detail in context.

Source truth and media: ExactPageLayout/StreamField paragraphs, original reviewer attribution; Antigravity initial proposal reserved. Approved genuine physician/clinical source only; editorial media labelled illustrative and traced in rights register. Real branch/environment photography remains owner requirement.

Composition: Source body remains intact; active contents and selected published headings become a personal reading agenda.

Interaction/static treatment: Reading progress, source-heading selection/copy, direct anchors.

Content priority: Primary: Read indications, limitations and clinical detail in context. Secondary: source context and genuine related destinations. No essential information hidden solely for decoration.

Mobile: Native contents disclosure, flowing clinical prose and horizontal tables.

Type/colour: Approved Bricolage/Manrope and content-role ink/paper/wine/sage/sand. Scene-specific scale/measure in reading.html. No generic new theme.

Access/performance: Server-rendered real text/links;44px control intent, explicit focus and keyboard/touch parity; native/reduced/noJS treatment; near-view graphics only; preserve mobile LCP≤2.5s and CLS≤0.1 in comparable lab checks.

Proof/source: home/templates/home/studio_v4/reading.html, frontend/src/studio-v4.js, home/static/css/studio-v4.css;1440/390 planned captures and named clip in JSON. Pending actual browser comparison; no pass claimed.



## T03 — Clinical-result gallery



Visitor purpose: Examine existing approved clinical evidence with captions and limits.

Source truth and media: Existing approved clinical gallery records/renditions/consent boundaries. Approved genuine physician/clinical source only; editorial media labelled illustrative and traced in rights register. Real branch/environment photography remains owner requirement.

Composition: Retain verified source gallery and high-contrast title; separate it from illustrative editorial art.

Interaction/static treatment: Existing accessible navigation/compare only; source images unchanged.

Content priority: Primary: Examine existing approved clinical evidence with captions and limits. Secondary: source context and genuine related destinations. No essential information hidden solely for decoration.

Mobile: Touch controls and captions remain visible at320; export mask only.

Type/colour: Approved Bricolage/Manrope and content-role ink/paper/wine/sage/sand. Scene-specific scale/measure in reading.html. No generic new theme.

Access/performance: Server-rendered real text/links;44px control intent, explicit focus and keyboard/touch parity; native/reduced/noJS treatment; near-view graphics only; preserve mobile LCP≤2.5s and CLS≤0.1 in comparable lab checks.

Proof/source: home/templates/home/studio_v4/reading.html, frontend/src/studio-v4.js, home/static/css/studio-v4.css;1440/390 planned captures and named clip in JSON. Pending actual browser comparison; no pass claimed.



## T04 — Treatment reading continuation



Visitor purpose: Choose relevant next published reading or request assessment.

Source truth and media: Published concern/treatment links, source clinical suitability note. Approved genuine physician/clinical source only; editorial media labelled illustrative and traced in rights register. Real branch/environment photography remains owner requirement.

Composition: Topic-linked reading shelf using genuine related pages, not an identical sales close.

Interaction/static treatment: Direct related guide links with their actual summaries; assessment before procedure.

Content priority: Primary: Choose relevant next published reading or request assessment. Secondary: source context and genuine related destinations. No essential information hidden solely for decoration.

Mobile: Short stacked links and one assessment action.

Type/colour: Approved Bricolage/Manrope and content-role ink/paper/wine/sage/sand. Scene-specific scale/measure in scenes/reading-close.html. No generic new theme.

Access/performance: Server-rendered real text/links;44px control intent, explicit focus and keyboard/touch parity; native/reduced/noJS treatment; near-view graphics only; preserve mobile LCP≤2.5s and CLS≤0.1 in comparable lab checks.

Proof/source: home/templates/home/studio_v4/scenes/reading-close.html, frontend/src/studio-v4.js, home/static/css/studio-v4.css;1440/390 planned captures and named clip in JSON. Pending actual browser comparison; no pass claimed.



## C01 — Condition education opening



Visitor purpose: Separate understanding a concern from selecting a procedure.

Source truth and media: ConditionPage when present; existing concern index if no ConditionPage fixture. Approved genuine physician/clinical source only; editorial media labelled illustrative and traced in rights register. Real branch/environment photography remains owner requirement.

Composition: Educational question jacket with concern-first route label and genuine topic art.

Interaction/static treatment: Read source chapters, then related care; no recommendation quiz.

Content priority: Primary: Separate understanding a concern from selecting a procedure. Secondary: source context and genuine related destinations. No essential information hidden solely for decoration.

Mobile: Short question hierarchy before art, retain essential clinical intro.

Type/colour: Approved Bricolage/Manrope and content-role ink/paper/wine/sage/sand. Scene-specific scale/measure in reading.html. No generic new theme.

Access/performance: Server-rendered real text/links;44px control intent, explicit focus and keyboard/touch parity; native/reduced/noJS treatment; near-view graphics only; preserve mobile LCP≤2.5s and CLS≤0.1 in comparable lab checks.

Proof/source: home/templates/home/studio_v4/reading.html, frontend/src/studio-v4.js, home/static/css/studio-v4.css;1440/390 planned captures and named clip in JSON. Pending actual browser comparison; no pass claimed.



## C02 — Condition chapters



Visitor purpose: Understand sourced signs, context and limitations.

Source truth and media: Published condition body/ToC; no new symptom or outcome claims. Approved genuine physician/clinical source only; editorial media labelled illustrative and traced in rights register. Real branch/environment photography remains owner requirement.

Composition: Question-led anchors preserve every clinical paragraph and avoid treatment-sales framing.

Interaction/static treatment: Active source ToC and reading agenda only.

Content priority: Primary: Understand sourced signs, context and limitations. Secondary: source context and genuine related destinations. No essential information hidden solely for decoration.

Mobile: One readable column, collapsible navigation.

Type/colour: Approved Bricolage/Manrope and content-role ink/paper/wine/sage/sand. Scene-specific scale/measure in reading.html. No generic new theme.

Access/performance: Server-rendered real text/links;44px control intent, explicit focus and keyboard/touch parity; native/reduced/noJS treatment; near-view graphics only; preserve mobile LCP≤2.5s and CLS≤0.1 in comparable lab checks.

Proof/source: home/templates/home/studio_v4/reading.html, frontend/src/studio-v4.js, home/static/css/studio-v4.css;1440/390 planned captures and named clip in JSON. Pending actual browser comparison; no pass claimed.



## C03 — Condition continuation



Visitor purpose: Find source-backed related reading and an assessment path.

Source truth and media: Existing published content/relationships only. Approved genuine physician/clinical source only; editorial media labelled illustrative and traced in rights register. Real branch/environment photography remains owner requirement.

Composition: Related-question shelf; when-to-consult wording only when actually in source.

Interaction/static treatment: Direct published links and request route.

Content priority: Primary: Find source-backed related reading and an assessment path. Secondary: source context and genuine related destinations. No essential information hidden solely for decoration.

Mobile: Source-related rows before quiet request action.

Type/colour: Approved Bricolage/Manrope and content-role ink/paper/wine/sage/sand. Scene-specific scale/measure in scenes/reading-close.html. No generic new theme.

Access/performance: Server-rendered real text/links;44px control intent, explicit focus and keyboard/touch parity; native/reduced/noJS treatment; near-view graphics only; preserve mobile LCP≤2.5s and CLS≤0.1 in comparable lab checks.

Proof/source: home/templates/home/studio_v4/scenes/reading-close.html, frontend/src/studio-v4.js, home/static/css/studio-v4.css;1440/390 planned captures and named clip in JSON. Pending actual browser comparison; no pass claimed.



## I01 — Directory opening/search



Visitor purpose: Find a published guide immediately.

Source truth and media: complete_groups and actual live published pages. Approved genuine physician/clinical source only; editorial media labelled illustrative and traced in rights register. Real branch/environment photography remains owner requirement.

Composition: Search-led editorial index with a current category count and topic-specific preview.

Interaction/static treatment: Live filtering with real result count and graceful clear/empty recovery.

Content priority: Primary: Find a published guide immediately. Secondary: source context and genuine related destinations. No essential information hidden solely for decoration.

Mobile: Search precedes artwork; all important links work without hover.

Type/colour: Approved Bricolage/Manrope and content-role ink/paper/wine/sage/sand. Scene-specific scale/measure in directory.html. No generic new theme.

Access/performance: Server-rendered real text/links;44px control intent, explicit focus and keyboard/touch parity; native/reduced/noJS treatment; near-view graphics only; preserve mobile LCP≤2.5s and CLS≤0.1 in comparable lab checks.

Proof/source: home/templates/home/studio_v4/directory.html, frontend/src/studio-v4.js, home/static/css/studio-v4.css;1440/390 planned captures and named clip in JSON. Pending actual browser comparison; no pass claimed.



## I02 — Directory categories



Visitor purpose: Understand category relationships and scan actual destinations.

Source truth and media: Existing category labels/page groupings, source excerpts. Approved genuine physician/clinical source only; editorial media labelled illustrative and traced in rights register. Real branch/environment photography remains owner requirement.

Composition: Unequal open reading groups with category anchors and meaningful source excerpts.

Interaction/static treatment: Current category link and relevant row preview; never gate guide links.

Content priority: Primary: Understand category relationships and scan actual destinations. Secondary: source context and genuine related destinations. No essential information hidden solely for decoration.

Mobile: Native category disclosures/anchors with readable rows.

Type/colour: Approved Bricolage/Manrope and content-role ink/paper/wine/sage/sand. Scene-specific scale/measure in directory.html. No generic new theme.

Access/performance: Server-rendered real text/links;44px control intent, explicit focus and keyboard/touch parity; native/reduced/noJS treatment; near-view graphics only; preserve mobile LCP≤2.5s and CLS≤0.1 in comparable lab checks.

Proof/source: home/templates/home/studio_v4/directory.html, frontend/src/studio-v4.js, home/static/css/studio-v4.css;1440/390 planned captures and named clip in JSON. Pending actual browser comparison; no pass claimed.



## I03 — Directory preview/empty



Visitor purpose: Confirm the chosen topic or recover from no match.

Source truth and media: entry.title/complete_excerpt/introduction and deterministic semantic media mapping. Approved genuine physician/clinical source only; editorial media labelled illustrative and traced in rights register. Real branch/environment photography remains owner requirement.

Composition: Preview combines actual title/excerpt and deliberate photo crop, replacing hash-assigned generic illustrations.

Interaction/static treatment: Focus mirrors pointer; clear search restores real groups and feedback.

Content priority: Primary: Confirm the chosen topic or recover from no match. Secondary: source context and genuine related destinations. No essential information hidden solely for decoration.

Mobile: Text overview disclosure per guide; no invisible hover information.

Type/colour: Approved Bricolage/Manrope and content-role ink/paper/wine/sage/sand. Scene-specific scale/measure in directory.html. No generic new theme.

Access/performance: Server-rendered real text/links;44px control intent, explicit focus and keyboard/touch parity; native/reduced/noJS treatment; near-view graphics only; preserve mobile LCP≤2.5s and CLS≤0.1 in comparable lab checks.

Proof/source: home/templates/home/studio_v4/directory.html, frontend/src/studio-v4.js, home/static/css/studio-v4.css;1440/390 planned captures and named clip in JSON. Pending actual browser comparison; no pass claimed.



## J01 — Journal feature



Visitor purpose: Find substantive published education.

Source truth and media: Live BlogPage source order, titles/intros/authors. Approved genuine physician/clinical source only; editorial media labelled illustrative and traced in rights register. Real branch/environment photography remains owner requirement.

Composition: Actual feature-story spread with distinct title-led cover and source excerpt, not notebook repetition.

Interaction/static treatment: Cover/heading opens actual story; native issue navigation.

Content priority: Primary: Find substantive published education. Secondary: source context and genuine related destinations. No essential information hidden solely for decoration.

Mobile: Feature image and introduction compact, first story immediately legible.

Type/colour: Approved Bricolage/Manrope and content-role ink/paper/wine/sage/sand. Scene-specific scale/measure in journal.html. No generic new theme.

Access/performance: Server-rendered real text/links;44px control intent, explicit focus and keyboard/touch parity; native/reduced/noJS treatment; near-view graphics only; preserve mobile LCP≤2.5s and CLS≤0.1 in comparable lab checks.

Proof/source: home/templates/home/studio_v4/journal.html, frontend/src/studio-v4.js, home/static/css/studio-v4.css;1440/390 planned captures and named clip in JSON. Pending actual browser comparison; no pass claimed.



## J02 — Journal archive



Visitor purpose: Browse related questions with visual recognition.

Source truth and media: Actual published article list and rights manifest; Antigravity second proposal reserved. Approved genuine physician/clinical source only; editorial media labelled illustrative and traced in rights register. Real branch/environment photography remains owner requirement.

Composition: Semantic photographic/type cover family with different crops/scales and topic titles.

Interaction/static treatment: Preserve reversible issue/fan; source previews and categories when supported.

Content priority: Primary: Browse related questions with visual recognition. Secondary: source context and genuine related destinations. No essential information hidden solely for decoration.

Mobile: Reading list with selected cover details, one DOM per story.

Type/colour: Approved Bricolage/Manrope and content-role ink/paper/wine/sage/sand. Scene-specific scale/measure in journal.html. No generic new theme.

Access/performance: Server-rendered real text/links;44px control intent, explicit focus and keyboard/touch parity; native/reduced/noJS treatment; near-view graphics only; preserve mobile LCP≤2.5s and CLS≤0.1 in comparable lab checks.

Proof/source: home/templates/home/studio_v4/journal.html, frontend/src/studio-v4.js, home/static/css/studio-v4.css;1440/390 planned captures and named clip in JSON. Pending actual browser comparison; no pass claimed.



## J03 — Journal next reading



Visitor purpose: Keep reading without losing a real route.

Source truth and media: Published journal destinations only. Approved genuine physician/clinical source only; editorial media labelled illustrative and traced in rights register. Real branch/environment photography remains owner requirement.

Composition: Related actual story links and concern/treatment index destinations.

Interaction/static treatment: Deliberate static direct links.

Content priority: Primary: Keep reading without losing a real route. Secondary: source context and genuine related destinations. No essential information hidden solely for decoration.

Mobile: Short accessible list, no conversion obstacle.

Type/colour: Approved Bricolage/Manrope and content-role ink/paper/wine/sage/sand. Scene-specific scale/measure in scenes/reading-close.html. No generic new theme.

Access/performance: Server-rendered real text/links;44px control intent, explicit focus and keyboard/touch parity; native/reduced/noJS treatment; near-view graphics only; preserve mobile LCP≤2.5s and CLS≤0.1 in comparable lab checks.

Proof/source: home/templates/home/studio_v4/scenes/reading-close.html, frontend/src/studio-v4.js, home/static/css/studio-v4.css;1440/390 planned captures and named clip in JSON. Pending actual browser comparison; no pass claimed.



## A01 — Article jacket/reviewer



Visitor purpose: Identify the exact question and its review context.

Source truth and media: BlogPage title/introduction/reviewer/date and source body. Approved genuine physician/clinical source only; editorial media labelled illustrative and traced in rights register. Real branch/environment photography remains owner requirement.

Composition: Long-title editorial jacket with real reviewer/date and topic-specific cover treatment.

Interaction/static treatment: Source chapter navigation, static artwork.

Content priority: Primary: Identify the exact question and its review context. Secondary: source context and genuine related destinations. No essential information hidden solely for decoration.

Mobile: Title remains whole at320; no arbitrary word splits.

Type/colour: Approved Bricolage/Manrope and content-role ink/paper/wine/sage/sand. Scene-specific scale/measure in reading.html. No generic new theme.

Access/performance: Server-rendered real text/links;44px control intent, explicit focus and keyboard/touch parity; native/reduced/noJS treatment; near-view graphics only; preserve mobile LCP≤2.5s and CLS≤0.1 in comparable lab checks.

Proof/source: home/templates/home/studio_v4/reading.html, frontend/src/studio-v4.js, home/static/css/studio-v4.css;1440/390 planned captures and named clip in JSON. Pending actual browser comparison; no pass claimed.



## A02 — Article long read



Visitor purpose: Read useful clinical education comfortably.

Source truth and media: Every source paragraph/list/table; no shortened clinical information. Approved genuine physician/clinical source only; editorial media labelled illustrative and traced in rights register. Real branch/environment photography remains owner requirement.

Composition: Long-form Manrope reading, varied source heading rhythm, optional chosen reading agenda.

Interaction/static treatment: Active contents/progress/copy published headings.

Content priority: Primary: Read useful clinical education comfortably. Secondary: source context and genuine related destinations. No essential information hidden solely for decoration.

Mobile: Native disclosure and flowing prose, no sticky obstruction.

Type/colour: Approved Bricolage/Manrope and content-role ink/paper/wine/sage/sand. Scene-specific scale/measure in reading.html. No generic new theme.

Access/performance: Server-rendered real text/links;44px control intent, explicit focus and keyboard/touch parity; native/reduced/noJS treatment; near-view graphics only; preserve mobile LCP≤2.5s and CLS≤0.1 in comparable lab checks.

Proof/source: home/templates/home/studio_v4/reading.html, frontend/src/studio-v4.js, home/static/css/studio-v4.css;1440/390 planned captures and named clip in JSON. Pending actual browser comparison; no pass claimed.



## A03 — Article continuation



Visitor purpose: Follow another relevant published question.

Source truth and media: Live BlogPage list and current source relationships. Approved genuine physician/clinical source only; editorial media labelled illustrative and traced in rights register. Real branch/environment photography remains owner requirement.

Composition: Three actual adjacent/related reading routes with titles and existing excerpts.

Interaction/static treatment: Direct links and quiet clinic context.

Content priority: Primary: Follow another relevant published question. Secondary: source context and genuine related destinations. No essential information hidden solely for decoration.

Mobile: One next-story feature plus text-only secondary choices.

Type/colour: Approved Bricolage/Manrope and content-role ink/paper/wine/sage/sand. Scene-specific scale/measure in scenes/reading-close.html. No generic new theme.

Access/performance: Server-rendered real text/links;44px control intent, explicit focus and keyboard/touch parity; native/reduced/noJS treatment; near-view graphics only; preserve mobile LCP≤2.5s and CLS≤0.1 in comparable lab checks.

Proof/source: home/templates/home/studio_v4/scenes/reading-close.html, frontend/src/studio-v4.js, home/static/css/studio-v4.css;1440/390 planned captures and named clip in JSON. Pending actual browser comparison; no pass claimed.



## L01 — Clinic identity/arrival



Visitor purpose: Know the actual branch and plan arrival.

Source truth and media: Clinic.name/address/map; approved slot display; hero only when genuinely supplied. Approved genuine physician/clinical source only; editorial media labelled illustrative and traced in rights register. Real branch/environment photography remains owner requirement.

Composition: Branch address plate and visit essentials before media; no fictional clinic photographs.

Interaction/static treatment: Directions and selection of the real branch.

Content priority: Primary: Know the actual branch and plan arrival. Secondary: source context and genuine related destinations. No essential information hidden solely for decoration.

Mobile: Identity/address then touch directions and verified slots.

Type/colour: Approved Bricolage/Manrope and content-role ink/paper/wine/sage/sand. Scene-specific scale/measure in location.html. No generic new theme.

Access/performance: Server-rendered real text/links;44px control intent, explicit focus and keyboard/touch parity; native/reduced/noJS treatment; near-view graphics only; preserve mobile LCP≤2.5s and CLS≤0.1 in comparable lab checks.

Proof/source: home/templates/home/studio_v4/location.html, frontend/src/studio-v4.js, home/static/css/studio-v4.css;1440/390 planned captures and named clip in JSON. Pending actual browser comparison; no pass claimed.



## L02 — Clinic comparison



Visitor purpose: Compare two real branches.

Source truth and media: Same truth and protection as H11. Approved genuine physician/clinical source only; editorial media labelled illustrative and traced in rights register. Real branch/environment photography remains owner requirement.

Composition: Reuse H11 benchmark without duplicated route introduction.

Interaction/static treatment: Selected dossier and compare/copy actions.

Content priority: Primary: Compare two real branches. Secondary: source context and genuine related destinations. No essential information hidden solely for decoration.

Mobile: Keep approved mobile dossier and quick actions.

Type/colour: Approved Bricolage/Manrope and content-role ink/paper/wine/sage/sand. Scene-specific scale/measure in branches.html. No generic new theme.

Access/performance: Retain approved clinic controls/slots and real media; no added runtime.

Proof/source: home/templates/home/studio_v4/branches.html, frontend/src/studio-v4.js, home/static/css/studio-v4.css;1440/390 planned captures and named clip in JSON. Pending actual browser comparison; no pass claimed.



## L03 — Visit preparation/directions



Visitor purpose: Prepare the practical steps without assuming availability.

Source truth and media: Existing checklist, Clinic.directions when supplied, real other branch URL. Approved genuine physician/clinical source only; editorial media labelled illustrative and traced in rights register. Real branch/environment photography remains owner requirement.

Composition: A compact arrival checklist with source direction text and neighbouring branch route.

Interaction/static treatment: Local checkbox count; no saved patient data or reservation.

Content priority: Primary: Prepare the practical steps without assuming availability. Secondary: source context and genuine related destinations. No essential information hidden solely for decoration.

Mobile: Checklist with clear spacing, direct Maps/reception/request.

Type/colour: Approved Bricolage/Manrope and content-role ink/paper/wine/sage/sand. Scene-specific scale/measure in location.html. No generic new theme.

Access/performance: Server-rendered real text/links;44px control intent, explicit focus and keyboard/touch parity; native/reduced/noJS treatment; near-view graphics only; preserve mobile LCP≤2.5s and CLS≤0.1 in comparable lab checks.

Proof/source: home/templates/home/studio_v4/location.html, frontend/src/studio-v4.js, home/static/css/studio-v4.css;1440/390 planned captures and named clip in JSON. Pending actual browser comparison; no pass claimed.



## B01 — Request opening



Visitor purpose: Understand and reach the request form quickly.

Source truth and media: Existing request controller and honest process copy. Approved genuine physician/clinical source only; editorial media labelled illustrative and traced in rights register. Real branch/environment photography remains owner requirement.

Composition: Short request-process strip above early fields; quiet supporting context instead of another oversized hero.

Interaction/static treatment: Direct move to form and explicit reception-confirmation explanation.

Content priority: Primary: Understand and reach the request form quickly. Secondary: source context and genuine related destinations. No essential information hidden solely for decoration.

Mobile: Form appears early, optional helper follows essential labels.

Type/colour: Approved Bricolage/Manrope and content-role ink/paper/wine/sage/sand. Scene-specific scale/measure in booking.html. No generic new theme.

Access/performance: Server-rendered real text/links;44px control intent, explicit focus and keyboard/touch parity; native/reduced/noJS treatment; near-view graphics only; preserve mobile LCP≤2.5s and CLS≤0.1 in comparable lab checks.

Proof/source: home/templates/home/studio_v4/booking.html, frontend/src/studio-v4.js, home/static/css/studio-v4.css;1440/390 planned captures and named clip in JSON. Pending actual browser comparison; no pass claimed.



## B02 — Fields/help/error recovery



Visitor purpose: Prepare accurate details and correct errors.

Source truth and media: Existing form field schema, privacy wording and selected original nonhuman helper. Approved genuine physician/clinical source only; editorial media labelled illustrative and traced in rights register. Real branch/environment photography remains owner requirement.

Composition: Clear field groups and concise optional paper helper, with meaningful completeness feedback.

Interaction/static treatment: Native validation/focus recovery; existing patient OPD conditional field; no fake staff.

Content priority: Primary: Prepare accurate details and correct errors. Secondary: source context and genuine related destinations. No essential information hidden solely for decoration.

Mobile: Generous touch labels and simple grouped sections; all field explanations readable.

Type/colour: Approved Bricolage/Manrope and content-role ink/paper/wine/sage/sand. Scene-specific scale/measure in booking.html. No generic new theme.

Access/performance: Server-rendered real text/links;44px control intent, explicit focus and keyboard/touch parity; native/reduced/noJS treatment; near-view graphics only; preserve mobile LCP≤2.5s and CLS≤0.1 in comparable lab checks.

Proof/source: home/templates/home/studio_v4/booking.html, frontend/src/studio-v4.js, home/static/css/studio-v4.css;1440/390 planned captures and named clip in JSON. Pending actual browser comparison; no pass claimed.



## B03 — Request preparation/result



Visitor purpose: Review and send a request while understanding its status.

Source truth and media: Existing controller/real WhatsApp number; no confirmed-booking claim. Approved genuine physician/clinical source only; editorial media labelled illustrative and traced in rights register. Real branch/environment photography remains owner requirement.

Composition: One review/send action with explicit unconfirmed state and direct reception alternative.

Interaction/static treatment: Existing WhatsApp message preparation; tests intercept window.open.

Content priority: Primary: Review and send a request while understanding its status. Secondary: source context and genuine related destinations. No essential information hidden solely for decoration.

Mobile: Full-width action and persistent honest status.

Type/colour: Approved Bricolage/Manrope and content-role ink/paper/wine/sage/sand. Scene-specific scale/measure in booking.html. No generic new theme.

Access/performance: Server-rendered real text/links;44px control intent, explicit focus and keyboard/touch parity; native/reduced/noJS treatment; near-view graphics only; preserve mobile LCP≤2.5s and CLS≤0.1 in comparable lab checks.

Proof/source: home/templates/home/studio_v4/booking.html, frontend/src/studio-v4.js, home/static/css/studio-v4.css;1440/390 planned captures and named clip in JSON. Pending actual browser comparison; no pass claimed.



## X01 — Contact routes



Visitor purpose: Choose call, WhatsApp, clinic or request quickly.

Source truth and media: SiteSettings phones/WhatsApp and existing clinical brand/contact copy. Approved genuine physician/clinical source only; editorial media labelled illustrative and traced in rights register. Real branch/environment photography remains owner requirement.

Composition: Purpose-specific reception desk with contact hierarchy and two clinic context.

Interaction/static treatment: Direct genuine contact actions; no theatrical hover dependency.

Content priority: Primary: Choose call, WhatsApp, clinic or request quickly. Secondary: source context and genuine related destinations. No essential information hidden solely for decoration.

Mobile: Call/WhatsApp/request before secondary explanatory content.

Type/colour: Approved Bricolage/Manrope and content-role ink/paper/wine/sage/sand. Scene-specific scale/measure in contact.html. No generic new theme.

Access/performance: Server-rendered real text/links;44px control intent, explicit focus and keyboard/touch parity; native/reduced/noJS treatment; near-view graphics only; preserve mobile LCP≤2.5s and CLS≤0.1 in comparable lab checks.

Proof/source: home/templates/home/studio_v4/contact.html, frontend/src/studio-v4.js, home/static/css/studio-v4.css;1440/390 planned captures and named clip in JSON. Pending actual browser comparison; no pass claimed.



## X02 — About identity



Visitor purpose: Understand the practice and where its authority comes from.

Source truth and media: page.title/introduction and published About body. Approved genuine physician/clinical source only; editorial media labelled illustrative and traced in rights register. Real branch/environment photography remains owner requirement.

Composition: Source-led identity opening with genuine physician/clinic doorways, not a stock facility image.

Interaction/static treatment: Direct professional/clinic/treatment paths.

Content priority: Primary: Understand the practice and where its authority comes from. Secondary: source context and genuine related destinations. No essential information hidden solely for decoration.

Mobile: Short identity then three meaningful destinations.

Type/colour: Approved Bricolage/Manrope and content-role ink/paper/wine/sage/sand. Scene-specific scale/measure in utility.html. No generic new theme.

Access/performance: Server-rendered real text/links;44px control intent, explicit focus and keyboard/touch parity; native/reduced/noJS treatment; near-view graphics only; preserve mobile LCP≤2.5s and CLS≤0.1 in comparable lab checks.

Proof/source: home/templates/home/studio_v4/utility.html, frontend/src/studio-v4.js, home/static/css/studio-v4.css;1440/390 planned captures and named clip in JSON. Pending actual browser comparison; no pass claimed.



## X03 — About long-form/practice



Visitor purpose: Read the published practice context and locate care.

Source truth and media: ExactPageLayout/StreamField About and existing branch data. Approved genuine physician/clinical source only; editorial media labelled illustrative and traced in rights register. Real branch/environment photography remains owner requirement.

Composition: Readable sourced chapters, quiet chapter orientation, ending at preserved clinic scene.

Interaction/static treatment: Native contents and practical locations, static prose.

Content priority: Primary: Read the published practice context and locate care. Secondary: source context and genuine related destinations. No essential information hidden solely for decoration.

Mobile: Ordinary source reading; no decorative columns.

Type/colour: Approved Bricolage/Manrope and content-role ink/paper/wine/sage/sand. Scene-specific scale/measure in utility.html. No generic new theme.

Access/performance: Server-rendered real text/links;44px control intent, explicit focus and keyboard/touch parity; native/reduced/noJS treatment; near-view graphics only; preserve mobile LCP≤2.5s and CLS≤0.1 in comparable lab checks.

Proof/source: home/templates/home/studio_v4/utility.html, frontend/src/studio-v4.js, home/static/css/studio-v4.css;1440/390 planned captures and named clip in JSON. Pending actual browser comparison; no pass claimed.



## S01 — Search task



Visitor purpose: Enter or refine an actual site query.

Source truth and media: Existing search_query/search_results and real published pages. Approved genuine physician/clinical source only; editorial media labelled illustrative and traced in rights register. Real branch/environment photography remains owner requirement.

Composition: Search-led opening with visible current term and simple clinical-information scope.

Interaction/static treatment: Native GET search and retained query; no artificial recommendations.

Content priority: Primary: Enter or refine an actual site query. Secondary: source context and genuine related destinations. No essential information hidden solely for decoration.

Mobile: Input and submit visible first.

Type/colour: Approved Bricolage/Manrope and content-role ink/paper/wine/sage/sand. Scene-specific scale/measure in search.html. No generic new theme.

Access/performance: Server-rendered real text/links;44px control intent, explicit focus and keyboard/touch parity; native/reduced/noJS treatment; near-view graphics only; preserve mobile LCP≤2.5s and CLS≤0.1 in comparable lab checks.

Proof/source: home/templates/home/studio_v4/search.html, frontend/src/studio-v4.js, home/static/css/studio-v4.css;1440/390 planned captures and named clip in JSON. Pending actual browser comparison; no pass claimed.



## S02 — Results/empty



Visitor purpose: Scan relevant source results or recover when none match.

Source truth and media: Native Wagtail search results/count/paginator. Approved genuine physician/clinical source only; editorial media labelled illustrative and traced in rights register. Real branch/environment photography remains owner requirement.

Composition: Open result titles with source context and pagination, explicit empty recovery.

Interaction/static treatment: Real result links and query correction.

Content priority: Primary: Scan relevant source results or recover when none match. Secondary: source context and genuine related destinations. No essential information hidden solely for decoration.

Mobile: Readable rows; pagination touch targets.

Type/colour: Approved Bricolage/Manrope and content-role ink/paper/wine/sage/sand. Scene-specific scale/measure in search.html. No generic new theme.

Access/performance: Server-rendered real text/links;44px control intent, explicit focus and keyboard/touch parity; native/reduced/noJS treatment; near-view graphics only; preserve mobile LCP≤2.5s and CLS≤0.1 in comparable lab checks.

Proof/source: home/templates/home/studio_v4/search.html, frontend/src/studio-v4.js, home/static/css/studio-v4.css;1440/390 planned captures and named clip in JSON. Pending actual browser comparison; no pass claimed.



## S03 — 404 recovery



Visitor purpose: Recover from a missing route.

Source truth and media: 404 status and existing public destinations. Approved genuine physician/clinical source only; editorial media labelled illustrative and traced in rights register. Real branch/environment photography remains owner requirement.

Composition: Direct search/concern/treatment/clinic recovery paths with clear hierarchy.

Interaction/static treatment: Useful native links, no animated error toy.

Content priority: Primary: Recover from a missing route. Secondary: source context and genuine related destinations. No essential information hidden solely for decoration.

Mobile: Single concise recovery stack.

Type/colour: Approved Bricolage/Manrope and content-role ink/paper/wine/sage/sand. Scene-specific scale/measure in not_found.html. No generic new theme.

Access/performance: Server-rendered real text/links;44px control intent, explicit focus and keyboard/touch parity; native/reduced/noJS treatment; near-view graphics only; preserve mobile LCP≤2.5s and CLS≤0.1 in comparable lab checks.

Proof/source: home/templates/home/studio_v4/not_found.html, frontend/src/studio-v4.js, home/static/css/studio-v4.css;1440/390 planned captures and named clip in JSON. Pending actual browser comparison; no pass claimed.



## U01 — Policies and supporting reads



Visitor purpose: Understand policies and boundaries comfortably.

Source truth and media: Exact published policy/disclaimer body, no deletions or embellished claims. Approved genuine physician/clinical source only; editorial media labelled illustrative and traced in rights register. Real branch/environment photography remains owner requirement.

Composition: Deliberately static reading sheet with genuine contents and quiet contact links.

Interaction/static treatment: Native contents; no graphics over legal/medical paragraphs.

Content priority: Primary: Understand policies and boundaries comfortably. Secondary: source context and genuine related destinations. No essential information hidden solely for decoration.

Mobile: Readable source text and tables at320.

Type/colour: Approved Bricolage/Manrope and content-role ink/paper/wine/sage/sand. Scene-specific scale/measure in utility.html. No generic new theme.

Access/performance: Server-rendered real text/links;44px control intent, explicit focus and keyboard/touch parity; native/reduced/noJS treatment; near-view graphics only; preserve mobile LCP≤2.5s and CLS≤0.1 in comparable lab checks.

Proof/source: home/templates/home/studio_v4/utility.html, frontend/src/studio-v4.js, home/static/css/studio-v4.css;1440/390 planned captures and named clip in JSON. Pending actual browser comparison; no pass claimed.



## U02 — Area information



Visitor purpose: Find local information without assuming a new branch exists.

Source truth and media: local_search_area and published source; no invented clinic/availability. Approved genuine physician/clinical source only; editorial media labelled illustrative and traced in rights register. Real branch/environment photography remains owner requirement.

Composition: Local-information index explicitly points to two real Jammu branches.

Interaction/static treatment: Real area/treatment links and clinic routes.

Content priority: Primary: Find local information without assuming a new branch exists. Secondary: source context and genuine related destinations. No essential information hidden solely for decoration.

Mobile: Plain linked local index with factual branch disclaimer.

Type/colour: Approved Bricolage/Manrope and content-role ink/paper/wine/sage/sand. Scene-specific scale/measure in utility.html. No generic new theme.

Access/performance: Server-rendered real text/links;44px control intent, explicit focus and keyboard/touch parity; native/reduced/noJS treatment; near-view graphics only; preserve mobile LCP≤2.5s and CLS≤0.1 in comparable lab checks.

Proof/source: home/templates/home/studio_v4/utility.html, frontend/src/studio-v4.js, home/static/css/studio-v4.css;1440/390 planned captures and named clip in JSON. Pending actual browser comparison; no pass claimed.



## U03 — Request-status utility



Visitor purpose: Understand that the page cannot verify a sent/confirmed appointment.

Source truth and media: Existing request-status text and real WhatsApp destination. Approved genuine physician/clinical source only; editorial media labelled illustrative and traced in rights register. Real branch/environment photography remains owner requirement.

Composition: Honest status explanation and reception route, no success theatre.

Interaction/static treatment: Direct reception contact; no generated confirmation.

Content priority: Primary: Understand that the page cannot verify a sent/confirmed appointment. Secondary: source context and genuine related destinations. No essential information hidden solely for decoration.

Mobile: Status first, then practical contact.

Type/colour: Approved Bricolage/Manrope and content-role ink/paper/wine/sage/sand. Scene-specific scale/measure in utility.html. No generic new theme.

Access/performance: Server-rendered real text/links;44px control intent, explicit focus and keyboard/touch parity; native/reduced/noJS treatment; near-view graphics only; preserve mobile LCP≤2.5s and CLS≤0.1 in comparable lab checks.

Proof/source: home/templates/home/studio_v4/utility.html, frontend/src/studio-v4.js, home/static/css/studio-v4.css;1440/390 planned captures and named clip in JSON. Pending actual browser comparison; no pass claimed.



## E01 — CMS builder/hybrid and missing media



Visitor purpose: Keep editorial control and robust rendering.

Source truth and media: Published builder/hybrid content and actual image availability. Approved genuine physician/clinical source only; editorial media labelled illustrative and traced in rights register. Real branch/environment photography remains owner requirement.

Composition: Native builder/hybrid content keeps its own semantic order; missing imagery leaves useful text, never a fake replacement.

Interaction/static treatment: Existing Wagtail edit fields/StreamField and static fallback.

Content priority: Primary: Keep editorial control and robust rendering. Secondary: source context and genuine related destinations. No essential information hidden solely for decoration.

Mobile: Source blocks remain responsive; no empty imagery gate.

Type/colour: Approved Bricolage/Manrope and content-role ink/paper/wine/sage/sand. Scene-specific scale/measure in page.html. No generic new theme.

Access/performance: Server-rendered real text/links;44px control intent, explicit focus and keyboard/touch parity; native/reduced/noJS treatment; near-view graphics only; preserve mobile LCP≤2.5s and CLS≤0.1 in comparable lab checks.

Proof/source: home/templates/home/studio_v4/page.html, frontend/src/studio-v4.js, home/static/css/studio-v4.css;1440/390 planned captures and named clip in JSON. Pending actual browser comparison; no pass claimed.