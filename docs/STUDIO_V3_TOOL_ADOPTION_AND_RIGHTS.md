# Studio V3 — tool, asset and factual decisions

## Selected runtime

Existing Wagtail/Django remains authoritative. studio-v3.js imports the preserved Studio controller and adds one scene-scoped lazy OGL material, one desktop-near-view GSAP Flip branch transition and native editorial interactions. It does not import React/R3F/ShaderGradient/Paper/Lenis/LiquidGlass. Lab dependencies stay under tools/creative-lab with their own pinned lockfile and generated static path. Production URLconf does not include the lab. All V3 templates require loopback, review settings and the v37 switch; prototype=studio-v2 restores original V2 in this worktree. Original worktrees remain unchanged.

Core build measured new entry 2.41KB gzip, original material/OGL chunk15.23KB, Flip shared chunk36.10KB; compare full network transfers in final reports, not these numbers as total site JS. ShaderGradient/R3F comparison333.28KB gzip, Paper10.15KB, lab entry60.18KB before final pause cleanup. Build-time Vite patched to8.3.6 in both new lockfiles; no changes to V2. Security audits/build reports are packaged separately.

Original material uses no texture, HDR, remote shader/CDN or clinical image. Physical drawing buffer capped360,000pixels, 30fps target; mobile starts static until requested. Offscreen/hidden/reduced and context-loss paths are checked separately. Local SwiftShader timings do not establish real mobile GPU or field INP performance. ShaderGradient's initial Three incompatibility is preserved in the development-failure log rather than hidden.

## Rights and medical trust

Six new original SVGs and their hashes/roles are in home/static/images/studio-v3/sources.json. Fourteen original line icons are in symbols.html, not extracted from Iconly. The original GLSL is in v3-material.js. These graphics are paper, questions and books, never anatomy, doctor/clinic imagery, patient results or device models. No AI physician or clinic photograph was generated.

Existing photographs retain their individual original source/permission records (docs/AASTHA_IMAGE_LICENSE_MANIFEST.md and the Studio source photo manifests). Illustrative editorial still lifes do not imply clinic facilities. The genuine physician photograph is retained. Clinical-result photographs remain source-protected and are masked/omitted in shared review exports. No additional stock acquisition was needed to create the new material library.

Iconly: no asset acquired, no paid account created, no commercial permission inferred. Public plan terms differ; future acquired icons need per-file licence/receipt before incorporation. Bible Strong root and avatar-web are AGPL-3.0-only; no embedded renderer, exported SVG/PNG/JSON or upstream character geometry used. Exported artwork is not automatically assumed exempt from renderer licence. Our three independent paper characters are clearly nonhuman navigation aids, not a clinician/reception agent, and only one small optional family is selected in core pages. Public use of upstream code/exports remains unapproved.

Liquid Logo's PolyForm Shield app was not copied. Apache2 Paper Shaders is a distinct dependency; actual API trial retained in lab with its notice. LiquidGlass vendor MIT source and local html2canvas MIT notices stay with the isolated control. ShaderGradient declares MIT in package metadata, but missing root licence text during intake prevents claiming complete rights clearance; keep local trial only pending clarification. OGL Unlicense and GSAP standard package licence remain in dependency metadata/notices. No paid proprietary Bencho source, stock result, patient likeness or trademark was copied.

## Factual audit

Display clinic10:00AM–8:00PM; Karan Nagar/Amphalla consultation11:00AM–3:00PM, Paloura6:00PM–8:00PM. Same-day reception confirmation, no every-day availability claim. Dr. Cheena Langer: MD Dermatology, Venereology & Leprology; dermatologist, laser and hair-transplant specialist. Existing approved body paragraphs, phone numbers, addresses, URLs, metadata and schema are preserved and compared by the read-only route audit.

Important inherited data discrepancy: the isolated CMS ClinicLocation.doctor_hours fields contain older day-specific text. V3 uses the same owner-confirmed display slots as V2 through editorial_studio_v3.v3_doctor_slot rather than showing those stale strings. No record/revision was silently rewritten. The owner should reconcile those underlying fields through the CMS before any later publication; this local design task makes no production correction. Fee/follow-up release-audit exceptions remain inherited, not newly asserted facts.

All booking tests use dummy data and intercept window.open. A prepared WhatsApp request remains unconfirmed; reception must respond. Reading-point selections and visit checklists are local browser state, never a medical recommendation or new patient record. No new efficacy, credentials, awards, prices, results, reviews or travel times introduced.

## Scope and restart

Worktree C:/Projects/aastha-studio-v3-creative-tech; branch codex/aastha-studio-v3-creative-tech; protected parent f92c873b7e921d269ad53dbfab5e4f232b084e3a. Preview127.0.0.1:8033. Install frontend and tools/creative-lab locked dependencies with npm ci --ignore-scripts, build both, set DJANGO_SETTINGS_MODULE=tools.studio_v3_review_settings and AASTHA_EDITORIAL_V37=1, collectstatic, run .venv/Scripts/python.exe tools/serve_studio_v3.py --port8033. An existing isolated sanitized fixture/public media is required; never point these settings at production. Databases, secrets, clinical result assets and dependency folders are excluded from the review ZIP. This is a local owner-review candidate, not a production promotion.
