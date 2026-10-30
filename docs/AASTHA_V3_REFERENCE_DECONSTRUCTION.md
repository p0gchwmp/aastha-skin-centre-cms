# AASTHA 2.0 V3 — Stage 1: Primary Reference Deconstruction

**Project:** Aastha Skin & Dermato-Cosmetic Centre, Jammu (`SKIN, SEEN DIFFERENTLY`)  
**Branch:** `antigravity/skin-seen-differently-v3`  
**Date:** 30 October 2026

---

## 1. Primary Reference 1 — Drink NIRO (`https://www.allthingsniro.com/`)

### Real Browser Evidence Captured
- Opening Spatial Canvas (`1440×900`): `audit-artifacts/v3-references/niro-1-opening.png`, `audit-artifacts/references/niro-desktop-opening.png`
- Preloader / Transition State: `audit-artifacts/v3-references/niro-4-hover-story.png`
- Product Protagonist Stage (`DRINK NIRO` → `MASALA SODA`): `audit-artifacts/v3-references/niro-3-clicked-drink.png`
- Product Protagonist Stage Wheel Shift (`NIMBU SODA`): `audit-artifacts/v3-references/niro-6-drink-scrolled.png`
- Editorial Story Collage (`OUR STORY`): `audit-artifacts/v3-references/niro-5-clicked-story.png`
- Mobile Viewport (`390×844`): `audit-artifacts/references/niro-mobile-opening.png`

### Concrete Interactions & Visual Mechanics Observed
1. **3-Plane Spatial Occlusion (`niro-3-clicked-drink.png`, `niro-6-drink-scrolled.png`):**
   - Instead of placing text on the left and a product image in a box on the right, NIRO builds a **three-plane theatrical stage**:
     - **Plane 1 (Back):** Full-bleed color-drenched atmosphere (`#95A368` sage for Masala Soda; `#F7F5B2` lemon for Nimbu Soda) + botanical line-art leaves/fruit behind the type.
     - **Plane 2 (Mid):** Monumental serif typography (`MASALA SODA` / `NIMBU SODA` at `230.4px`) spanning the center of the viewport.
     - **Plane 3 (Front):** The physical protagonist object sits **directly in front of the typography**, partially occluding the middle letters (`MA [CAN] ALA / SO [CAN] DA`) with a grounded contact shadow.
2. **Edge-Peeking State Stamp (`niro-3-clicked-drink.png` left edge, `niro-6-drink-scrolled.png` right edge):**
   - A rotated oval stamp badge (`NIMBU SODA` / `MASALA SODA`) peeks into the viewport from the far left or right edge, inviting the visitor to trigger a full-viewport atmospheric transition.
3. **Tactile Archival Prints on a Drafting Grid (`niro-5-clicked-story.png`):**
   - On the `OUR STORY` view, the background is a warm drafting-paper grid (`#FFF6ED` with `1px` rules), and real founder photographs are mounted as tilted physical prints (`-4deg`, `+3deg`) with white borders and hand-drawn ink annotations.

### Specific Original Adaptation for Aastha (`SKIN, SEEN DIFFERENTLY`)
- **In Experience 01 (The Opening Cover) & Experience 03 (The Skin Index):**
  - We replace side-by-side boxes with **3-Plane Spatial Layering**: monumental `Cormorant Garamond` display typography sits on the middle plane while **Dr. Cheena Langer's archival portrait plate** (in the Cover) and the **sculptural dermatological specimen plate** (in the Skin Index) sit in the foreground plane with real depth, tactile archival mat borders, and subtle editorial tilt.
  - We adapt NIRO's **full-viewport atmospheric state shift** and **edge-peeking stamp trigger** into our **Skin Index Stage**, where switching concerns (`01 Acne & Scars` → `02 Pigmentation` → `03 Hair & Scalp` → `05 Laser Nocturne`) transforms the entire stage's background field, giant background classification word (`FOLLICULAR`, `MELANOCYTIC`, `TRICHOLOGY`, `PHOTOTHERMAL`), and foreground specimen plate.
- **What We Do NOT Copy:** Beverage cans, e-commerce `SHOP NOW` buttons, cart icons, audio player drawers, or locked non-scrolling `100vh` viewports that block natural document reading.

---

## 2. Primary Reference 2 — All Things WTF / WTFund (`https://allthingswtf.com/`)

### Browser Probe Status
- Automated Playwright navigation to both `https://allthingswtf.com/` and `https://www.allthingswtf.com/` returned `net::ERR_CONNECTION_RESET` from this workstation's network (`audit-artifacts/v3-references/v3-reference-probe.json`).
- **Status:** Live browser interactions on `allthingswtf.com` are marked **unverified via direct network probe** and evaluated from the Creative Director's documented interaction specifications.

### Documented Interaction Principles & Specific Aastha Adaptation
1. **Rewarding Horizontal & Pointer-Responsive Exploration:**
   - Rather than static vertical stacks of text paragraphs, exploration happens through tactile pointer movement, hover-triggered visual previews, and click-safe horizontal drag sequences.
2. **Adaptation for Aastha:**
   - **Interactive Diagnostic Lens Switcher on the Opening Cover:** Visitors can actively switch the cover's clinical lens (`01 Follicular & Acne`, `02 Pigment & Melasma`, `03 Hair & Scalp`) to transform the hero's specimen preview and clinical note in real time.
   - **Pointer-Reactive Specimen Stage & Click-Safe Drag Exhibition:** In the Skin Index (`Experience 03`) and Treatment Exhibition (`Experience 04` lead-in), pointer movement subtly shifts the specimen focal planes and spotlight (`--spot-x`, `--spot-y`), while touch and keyboard users have 100% equivalent controls.

---

## 3. Primary Reference 3 — Original Aastha Editorial Concept (`https://aastha-editorial-concept-preview.onrender.com/`)

### Real Browser Evidence Captured
- Opening Hero & Marquee (`1440×900`): `audit-artifacts/v3-references/concept-1-opening-1440x900.png`
- Concern Explorer State 01 (`Acne`): `audit-artifacts/v3-references/concept-2-concerns-default.png`
- Concern Explorer State 02 (`Pigmentation` — lilac stage transition): `audit-artifacts/v3-references/concept-3-concerns-pigmentation.png`
- Treatment Library Drag Rail (`01 / 06`): `audit-artifacts/v3-references/concept-5-treatment-rail.png`
- Full-Page Desktop & Mobile Baselines: `audit-artifacts/capture-baselines/concept-preview-desktop-full.png`, `audit-artifacts/references/aastha-concept-mobile-opening.png`

### What Worked in the Original Concept & What Was Lost in Migration
| Original Concept Feature | Source Location | What Worked | What Was Lost or Degraded in CMS Migration | How V3 (`SKIN, SEEN DIFFERENTLY`) Evolves It |
| :--- | :--- | :--- | :--- | :--- |
| **Nocturnal Bordeaux Hero + `"Dermatology, with clarity."`** | `concept-1-opening-1440x900.png` | High-authority dark wine atmosphere (`#2A0D18`) + memorable, concise 3-word medical proposition. | Portrait sat in a flat `#FFFFFF` box on the right; our rejected V2 prototype lost the nocturnal wine drama by turning the hero beige. | **Restores the nocturnal bordeaux world (`#1D0911` → `#3A0F21`)** AND integrates Dr. Cheena Langer's portrait into a **3-plane overlapping cover scene** with warm archival mat framing and live lens switching. |
| **Running Wine Service Marquee** | `editorial-concept-v2.css` L9–15 | Immediate kinetic energy connecting the hero to clinical facts. | Initially missing in CMS; restored as a basic strip. | Paired with a **counter-moving monumental serif chapter line** (`Diagnosis before intervention`) and accessible `Pause / Resume` control. |
| **Right-Edge Chapter Dock (`.section-dock`)** | `editorial-concept-v2.css` L80–83 | Gives the page the feel of an interactive publication with live scroll-chapter awareness. | **Completely lost** in the current CMS homepage. | **Restored and upgraded** as an accessible, labelled right-edge **Editorial Chapter Dock** (`01 Cover`, `02 Pulse`, `03 Skin Index`, `04 Exhibition`). |
| **Colour-Shifting Concern Stage** | `concept-2` & `concept-3` | Clicking `02 Pigmentation` shifted the stage background to lilac (`#E2D8EA`). | Stage was an empty box with just a word (`Acne` / `Pigmentation`) and a paragraph—no visual protagonist. | **Evolved into a full-bleed, unboxed 3-plane theatrical stage** where selecting a concern shifts the entire section's atmosphere, giant background classification typography, 3D anatomical specimen plate, interactive callout pins, and symptom route pills. |
