# Aastha 2.0 — Primary Visual Reference Atlas

**Purpose:** Evidence-driven art direction for an original, editorial, interactive dermatologist-led website in Jammu. These are references to *study*, not templates to copy or sources of unlicensed images.

## Must-compare existing Aastha experiences
- Original concept: https://aastha-editorial-concept-preview.onrender.com/
- Actual current CMS local preview: use whichever port is served from the migrated working repo, not the old OmniRush process.
- Original concept Git repo: https://github.com/p0gchwmp/aastha-skin-centre (`concept/editorial-interactive-v1`; verify branch)
- Original interactive source: `concept/index.html`, `assets/js/editorial-concept-v1.js`, `assets/js/editorial-concept-v2.js`, `assets/css/editorial-concept-v2.css`.
- Preserve the successful interaction ideas: service marquee, drag-compatible content exploration, concern states, route finder, scroll progress, process story, well-composed imagery and responsive design. Do not blindly resurrect every effect.

## Research matrix — inspect actual browser experience
| Reference | URL | What to evaluate for Aastha | What NOT to transfer |
| --- | --- | --- | --- |
| NIRO | https://www.allthingsniro.com/ | Brand personality, art direction, unusual but purposeful page composition | Trademarks, exact layout, fashion-first treatment of clinical information |
| WTF | https://www.allthingswtf.com/ | Experimental interactions, visual surprises, draggable/hover-led navigation where actually present | Confusing navigation or inaccessible hidden content |
| Obys | https://obys.agency/ | Typographic confidence, layout tension, dramatic transitions | Unnecessary heavy preloader or motion obscuring consultation |
| REJOUICE | https://www.rejouice.com/ | Cinematic pacing, strong creative concept, storytelling | Heavy full-screen media without mobile fallbacks |
| Ffern | https://ffern.co/ | Atmosphere, photograph/material relationships, a distinctive visual world | Pretending the clinic is a perfume retailer |
| Aesop | https://www.aesop.com/ | Restrained luxury, editorial product photography, navigation clarity | Product-store commerce UI, unlicensed assets |
| Kinfolk | https://www.kinfolk.com/ | Editorial type hierarchy, portrait-led storytelling, generous reading layouts | Excessively low-contrast microtype |
| The Gentlewoman | https://thegentlewoman.co.uk/ | Credible professional portraiture and publication composition | Editorial copy/layout copied verbatim |
| Augustinus Bader | https://augustinusbader.com/ | Skincare-adjacent image hierarchy, trust and sophistication | Cosmetic marketing claims or e-commerce patterns |
| Typology | https://www.typology.com/ | Skin-concern discovery, uncluttered treatment/product explanation | Implying self-diagnosis or equating services with cosmetics |
| Aastha original concept | https://aastha-editorial-concept-preview.onrender.com/ | Specific interactions, editorial rhythm and existing distinctive elements | Existing broken links, duplicate markup, performance problems |

## Coding/design quality repositories
- **Impeccable**: https://github.com/pbakaus/impeccable — inspect `README.md` and critique, typography, layout, animation, polish and audit workflows. It is a quality **method**, not Aastha's brand identity.
- **Hallmark**: https://github.com/Nutlope/hallmark — inspect `README.md`, `skills/hallmark/SKILL.md`, design Floor, preservation and slop checks. Use **custom/bespoke** direction, not a random catalog theme. Some of its heuristic rules are not universal; existing Aastha brand decisions take priority when justified.

## Required real-browser research protocol
1. Before redesigning, identify the **actual current local site process and repository root**, plus the original live concept. Capture desktop (1440x900 or 1440x1000) and mobile (390x844) screenshots. Include scrolling content, not only the hero.
2. For each reachable external reference, visit the URL, capture the opening page and one relevant internal/interactive state; test hover/click/scroll/touch where available. Record the **specific observed behavior**, screenshot filename, source URL and design lesson. Do not claim inspection if unavailable or blocked.
3. Create `docs/AASTHA_REFERENCE_OBSERVATIONS.md` with a compact table: site, screenshot/evidence path, observed composition, observed motion, actionable Aastha adaptation, reason against copying an element, accessibility/performance caveat.
4. Extract at most **two or three design principles per site**. Synthesize into 2 different **original** art directions with one strong signature idea each. An individual site must not determine the whole design.
5. Map the references to Aastha's actual sections: hero, service strip, concern education, treatments, doctor credibility, care narrative, real Jammu clinic locations, booking and footer.
6. Render **real working prototypes** from the existing Django/Wagtail code; preserve CMS data, real medical content, URLs, booking, WhatsApp and feature flag. Do not deliver a static HTML mockup as if the CMS is redesigned.
7. Compare candidates with current and original site using same viewports; record accessibility, performance, keyboard, reduced motion, mobile overflow, important actions and authentic image sources.
8. Stop after two prototypes for owner/ChatGPT visual selection. No production deployment or remote push.

## Creative constraints and quality bar
- A real dermatologist-led clinic, not a generic beauty retailer; do not fabricate credentials, treatments, outcomes, testimonials or patient imagery.
- Approved image of Dr. Cheena Langer remains authentic. Existing image may be resolution-limited; create a photography brief rather than hallucinating a new high-res portrait.
- Prefer real approved clinic photos and properly licensed editorial visuals. Track licence/attribution; screenshots of reference websites are **for internal critique only**, not reuse as website media.
- Design richness is desirable: purposeful motion, distinct layouts, interactions and imagery; no generic card farms, decorative blobs, endless fades, arbitrary sliders or overwhelming effects.
- Use existing Django 6 + Wagtail 7.4 + Motion 13.4. Preserve SSR, progressive enhancement, responsive image renditions, reduced-motion fallback, form paths and SEO.
- Known mobile LCP around 5s is an open problem. No unsupported claims of meeting the 2.5s target.
- Route/patient information must not be exposed through tools or external references.

## Owner approval scorecard (rate 1–5 with evidence)
1. Distinctive Aastha visual identity and brand fit.
2. Typography, composition, image quality and responsive art direction.
3. Purposeful animation and genuinely fun interactions.
4. Clinical clarity, trust and honest medical copy.
5. Navigation, booking/WhatsApp ease and CMS fidelity.
6. Mobile polish, accessibility and reduced motion.
7. Performance and maintainability.

**No choice is approved merely because it passes tests or uses popular reference sites.**
