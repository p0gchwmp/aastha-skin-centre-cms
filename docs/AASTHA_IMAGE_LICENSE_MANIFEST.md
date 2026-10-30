# Image-source and permission manifest — V5 review, 31 October 2026

This supersedes V4's blanket statements of clearance. No source file is deleted
or replaced. The existing V4 experiment remains available locally. V5 renders
only the approved physician portrait, through the existing Wagtail Image field.

## Approved Aastha photograph used in V5

| Asset | Source and rights evidence | Display and permitted scope |
|---|---|---|
| `dr-cheena-langer-approved.webp` | Existing project approval in `home/approved_media.py`, takeover brief and V4 report. Source: [current clinic portrait](https://www.aasthaskincentre.in/media/images/DSC_5241_1.max-900x900.format-webp.webp). Aastha's approved website media; no new ownership evidence is invented. | 596×900 source; unaltered, no filter, blending, rotation or face generation. Max 296 CSS px desktop, responsive Wagtail WebP renditions. Represents Dr. Cheena Langer only. |

The disposable local review initializes only public seed content, then uses that
same approved portrait bootstrap. Existing local and production records are not
rewritten. If an editor removes the portrait, V5 leaves the image absent rather
than inventing a replacement likeness.

## V4 stock photographs — retained, excluded from V5

“Claimed author” and the two IDs below are transcribed from the V4 document,
not independent proof that the downloaded bytes match that contributor's work.
All eight local files were visually reviewed in the V4 contact sheet and existing
captures; names/crops are not reliable descriptions of their content.

| Local file (all under `home/static/images/v4-editorial/`) | Source claimed by V4 | Claimed author | Audit disposition |
|---|---|---|---|
| `skin-natural-light.jpg` (960×1438) | [QXevDflbl8A](https://unsplash.com/photos/smiling-woman-wearing-white-and-black-pinstriped-collared-top-QXevDflbl8A), `photo-1544005313-94ddf0286df2` | Štefan Štefančík | Primary photo page confirms contributor and ordinary Unsplash licence. Styled portrait, not clinical evidence. No Aastha-specific model permission in repo; exclude from V5. |
| `skin-warm-profile.jpg` (960×1200) | [bqe0J0b26RQ](https://unsplash.com/photos/woman-staring-directly-at-camera-near-pink-wall-bqe0J0b26RQ), `photo-1531746020798-e6953c6e8e04` | Jimmy Fermin | Correct primary ID has lowercase `bqe`, unlike V4's `bQE`. Primary page explicitly discusses lighting and makeup, contradicting “unretouched pores” claims. Copyright licence documented; context/model permission unverified. Exclude. |
| `skin-freckles-closeup.jpg` (960×623) | [b1Hg7QI-zcc](https://unsplash.com/photos/b1Hg7QI-zcc), `photo-1509967419530-da38b4704bc6` | Jabari Timothy | Provenance mismatch unresolved. Local V4 hero shows a styled waist/face portrait, not the claimed nose/cheek freckle macro. Short photo page unavailable to verification tool; do not treat its claimed author or ID mapping as verified. Exclude. |
| `hair-crown-sunlight.jpg` (960×641) | [WXmHwPcFamo](https://unsplash.com/photos/WXmHwPcFamo), `photo-1522337360788-8b13dee7a37e` | Adam Winger | Source recorded, primary short URL unavailable during audit. A salon/hair photograph cannot establish Aastha hair results or clinic identity. Licence/release chain unverified; exclude. |
| `hair-dark-texture.jpg` (960×960) | [6W4F62sN_yI](https://unsplash.com/photos/6W4F62sN_yI), `photo-1519699047748-de8e457a634e` | Ayo Ogunseinde | General portrait, not a scalp diagnostic or result photograph. Individual source-to-bytes and model permission not established; exclude. |
| `space-travertine-daylight.jpg` (960×640) | [rEJxpBskj3Q](https://unsplash.com/photos/rEJxpBskj3Q), `photo-1507652313519-d4e9174996dd` | Roberto Nickson | Generic interior/bathroom imagery. Not an Aastha branch. No matching download/permission record established; exclude. |
| `still-amber-apothecary.jpg` (960×1440) | [513dBrMJ_5w](https://unsplash.com/photos/513dBrMJ_5w), `photo-1608571423902-eed4a5ad8108` | Nataliya Melnychuk | Still-life candidate, not evidence of equipment or formulation at Aastha. Source attribution and local-image match remain unverified; exclude. |
| `still-linen-eucalyptus.jpg` (960×1440) | [d2w-_1LJioQ](https://unsplash.com/photos/d2w-_1LJioQ), `photo-1617897903246-719242758050` | Nataliya Melnychuk | Still-life candidate. Claimed licence and local-image match not independently established; exclude. |

File SHA-256/dimensions are saved in the portable package's `image-hashes.json`.
No separate download history, patient consent or model release was found in the
materials reviewed. Absence of that evidence is not a declaration of infringement.

## Licence evidence and category distinctions

- **Approved Aastha:** the physician portrait above, as established by project
  approval records. No patient/result imagery added.
- **Properly licensed illustrative material used in V5:** none. Existing local
  Manrope fonts retain their licence notices; they are not photographs.
- **Copyright licence verified, clinical advertising permission unverified:**
  the two primary Unsplash photo pages above. Their ordinary copyright licence
  alone is not documented model consent for association with a medical concern.
- **Moodboard only:** NIRO, WTF, Typology, Aesop, Ffern, Kinfolk, Augustinus Bader,
  Pinterest references and the two unused Unsplash benchmarks listed in V4.
  No reference-site photography is copied into V5. Browser screenshots in the
  review package are design comparison evidence, not shipping assets.
- **Unverified:** remaining stock source mappings, authorship and any permission
  beyond what a verified photo page establishes. Preserved in V4, quarantined
  from the proposed V5 renderer.

The [Unsplash licence](https://unsplash.com/license) allows commercial copyright
use under its terms. Its [terms, section 5](https://unsplash.com/terms) separately
exclude rights in recognizable people, brands and depicted works from that
copyright grant, and explain that additional permission may depend on use.
V4's “unbranded therefore safe” reasoning is insufficient. A future illustrative
asset needs a matched primary source, contributor, applicable licence and any
required context permission before use; the review package is not publication.

## Photography that would most improve the next approved phase

An owner-approved daylight portrait of Dr. Langer at the real practice, ideally
at least 1200px wide, plus real branch details and consented non-patient clinical
environment imagery. V5 is deliberately composed around the existing 596px
portrait rather than manufacturing missing clinical material.
