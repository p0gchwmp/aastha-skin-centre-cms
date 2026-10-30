# V5 limited creative experiment — 31 October 2026

The owner's takeover brief authorizes the cover, transition and opening concern
experience only, before owner/ChatGPT approval of the remaining homepage. This
supersedes the older Phase 1-only and omnirush branch instructions for this task.
No theme generator, speculative dependency, remote push or deployment is used.

## Visual autopsy

Fresh browser captures: `audit-artifacts/v5-review/comparisons/`.

Five largest problems:

1. V4 spends three horizontal bands on reviewer controls, typography choices and
   repeated clinic identity before reaching its proposition. Mobile loses its
   opening to administrative chrome.
2. Its 5/4/3-column cover gives a stock beauty portrait more authority than the
   actual dermatologist. The portrait descriptions also do not match the visible
   images reliably: the supposed freckle macro is a made-up beauty portrait.
3. Its headline, lens explanation, qualifications and reassurance compete at
   once. The mobile primary action is below the first viewport.
4. Living Skin's orbit, V3's tilted specimen and classification words, and V4's
   ruled plates change the costume while keeping the same thesis: a serif
   brochure plus selection buttons. These devices do not help someone find care.
5. The rhythm remains control band / boxed prose / image plate. Concern selection
   changes a panel and stock photo rather than advancing a useful task. V4's
   muted ivory/stone and tiny uppercase captions reinforce the template quality.

Five strongest elements to retain:

1. The genuine, recognizable Dr. Cheena Langer portrait and real qualifications.
2. The original's concise promise of clarity and always-findable consultation.
3. A broad moving line of care areas as the bridge into discovery.
4. Existing concern-to-treatment routes and their educational, non-diagnostic job.
5. CMS-backed contact data, reception confirmation, feature flag and public URLs.

NIRO's live opening was inspected; the product-stage comparison also uses prior
project browser evidence because this run's loader blocked reliable activation.
The useful lesson is a
coherent protagonist and a state change that occupies the whole composition.
Its photos, stamps, props and sound are not Aastha assets. WTF returned
ERR_CONNECTION_RESET; no claim about its live behavior is made. The original
concept and production returned 200; staging first returned a Render 503 loading
screen. Existing V3/V4/Living Skin all returned 200 locally. See JSON for times
and exact responses; a loading screen is not a staging design review.

## Direction contract

THESIS: An open conversation with a real dermatologist. Care categories change
from a moving line into choices, then into useful guide routes. No specimen
theatre, simulated diagnosis, stock patient surrogate or template section stack.

OWN-WORLD: Aastha wine, clean white and cool petal, with a small muted gold signal.
Manrope carries clear, generous typography. The unchanged approved portrait is
kept under 300 CSS pixels wide. Spacious composition rather than framed plates.

STORY: Recognize the doctor and Jammu practice; request a consultation immediately
or explore a concern; choose a more specific reading route; reception confirms
appointment requests. No new treatment efficacy or physician quotes.

FIRST VIEWPORT: A quiet brand/navigation line, large two-line sans heading at left,
one sentence and consultation action below, a modest authentic portrait at right,
and a short concern invitation at the foot. Mobile composes the title, action and
portrait deliberately within the first screen rather than stacking a desktop grid.

FORM: Custom scoped continuation of the owned editorial prototype, implemented
directly in code per the owner's request. No preset generator or concept lottery.
The signature is a care-line-to-concern-field transformation using native scroll
and transform-only motion, then a deliberate two-step route chooser. Mobile gets
the complete static field. Keyboard and reduced-motion changes are immediate;
pointer selection has a 240ms spatial transition on desktop and mobile.

FINISH: unreviewed and undocumented is unfinished; this build ends with the finish
review, the verdict, DESIGN.md, and every shipping raster carrying its provenance.

## Implementation boundary

Add isolated `prototype_v5.html`, `editorial-v37-v5.css` and
`editorial-v37-v5.js`; add an explicit V5 branch in `home_page.html` and a
CMS-read-only template tag for the explorer's published pages. No other prototype
is replaced. The standard shell remains available on every existing route; V5
uses its own server-rendered navigation and contact links. Add a deterministic
loopback-only review settings module and capture/verification scripts.

Motion 13.4 remains in the shared shell. V5 adds no motion runtime: CSS,
requestAnimationFrame, native scroll and the Web Animations API are sufficient.
No GSAP, Lenis, WebGL, external fonts or new dependencies.

This is a local review candidate, not an approved site-wide design system.
