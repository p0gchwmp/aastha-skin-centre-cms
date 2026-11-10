# Studio V4 Batch 2 review

The local completion branch starts this batch at `37271d2`. Batch 1 evidence remains in its original folder. This batch uses a new `audit-artifacts/completion-batch-2` folder. The production renderer and artwork switches retain their default-off behaviour.

## Content decisions

| Page | Reconciled in V4 | Open clinical or editorial decision |
| --- | --- | --- |
| Dr. Cheena Langer | Five source FAQ questions, diagnosis-before-treatment explanation, direct clinical guides and a four-step visit sequence. Qualification uses the owner-confirmed degree wording. Selected work now links to the official 2024 DERMACON programme for the session on advances in melasma. The approved portrait remains the profile image. | The wording about years in medicine comes from the published clinic profile. Generic claims about teaching, credentials and conference roles remain outside the restored copy unless individually documented. |
| Karan Nagar / Amphalla | Address and branch landline from Wagtail, directions and request actions, clinic and doctor hours, practical preparation and source care paths. Five source FAQ questions restored. The dark schedule ledger keeps visit logistics together. | Confirm weekday doctor hours and Sunday clinic and procedure hours. Existing Wagtail branch photography field is empty in the review seed. |
| Paloura Chowk | Address and branch landline from Wagtail, directions and request actions, wide daylight schedule panel, source care links and five source FAQ questions. | Confirm the Sunday doctor window, reception and procedure hours. Existing Wagtail branch photography field is empty in the review seed. |
| Chemical Peels | Existing clinical body and FAQs retained. Removed the empty academic section left behind by the earlier credential hold. Added direct assessment and branch paths beside the guide. | Two source sentences attribute invited faculty activity specifically on chemical peels. The official programmes reviewed corroborate melasma roles. They do not establish the exact claim in the seed. Keep both sentences on hold pending the specific programme or clinic approval. |
| About | Recovered the source visit sequence and medical and procedural guide groups. The original practice introduction and approved physician photo frame a practical route into care. | Creative approval pending. |
| Contact | Direct reception call, WhatsApp, email and booking actions, followed by both real addresses, map and landline links. | The same schedule confirmation applies. |
| Home | Added a direct opening index for concerns, treatments and clinic visits beside the existing approved portrait and consultation CTA. | Creative approval pending. |
| /areas/ and 18 children | Retained as noindex in the local matrix. Held out of V4 search, the directories, primary navigation and the release proposal. | Owner disposition pending. |

Sources for the clinical reconciliation are the existing Wagtail published snapshots, the live clinic pages, the owner-confirmed project handoff and primary records. The clinical-copy hold affects presentation only. The stored source and revision history remain available for review. [Physician profile](https://www.aasthaskincentre.in/dr-cheena-langer/) · [Chemical Peels](https://www.aasthaskincentre.in/treatments/chemical-peels/) · [DERMACON programme](https://dermacon2024hyderabad.com/assets/images/Full_Programme_DERMACON2024.pdf) · [PigmentaryCon programme](https://pigmentarycon2024.com/pdf/PIGMENTARYCON-2024-schedule.pdf)

### Consultation schedules

| Branch | Owner-confirmed window used in local Wagtail fixture | Published clinic page |
| --- | --- | --- |
| Karan Nagar / Amphalla | Clinic 10:00 AM–8:00 PM. Doctor 11:00 AM–3:00 PM, confirm availability. | Doctor Monday–Saturday 11:00 AM–4:00 PM, Sunday 11:00 AM–3:00 PM. Reception Monday–Saturday 10:00 AM–8:00 PM, Sunday 10:00 AM–3:00 PM. Procedures Monday–Saturday 11:00 AM–8:00 PM, Sunday 11:00 AM–3:00 PM. |
| Paloura Chowk | Clinic 10:00 AM–8:00 PM. Doctor 6:00 PM–8:00 PM, confirm availability. | Doctor Monday–Saturday 6:00 PM–8:00 PM, Sunday 10:30 AM–12:00 PM. Reception Monday–Saturday 10:00 AM–8:00 PM, Sunday 10:00 AM–2:00 PM. Procedures Monday–Saturday 10:00 AM–8:00 PM, Sunday 10:30 AM–12:00 PM. |

This comparison covers the owner handoff, the public pages and disposable Wagtail records. The public weekday and Sunday schedules still require reception sign-off. The V4 preview reads Wagtail clinic and doctor hours and asks reception to confirm Sundays and procedure availability. Consultation policy answers share the existing editable ₹500 and one included same-concern follow-up within ten days. [Karan Nagar](https://www.aasthaskincentre.in/locations/karan-nagar/) · [Paloura](https://www.aasthaskincentre.in/locations/paloura/)

## Directory opening

The concerns opening uses a category rail, the actual patient-language index and a changing editorial photograph. Treatments opens with a fractional CO₂ guide plate beside the native treatment index. Category changes replace the visible rows, image, category label, excerpt and link. A compact native selector gives touch users the same filter. Search remains an ordinary GET form with live matching when scripting is available. The source category headings, 53 concern labels and all 52 treatment destinations stay in the server-rendered page.

## Cursor integration boundary

Cursor’s advanced folio and specialty experiments stay in their own worktree. The current branch exposes these existing integration points for any later approved adaptation.

- **Catalogue data.** Django provides `complete_groups` with stable category keys, source titles and introductions, and entries with live Wagtail page objects, source labels and descriptions. Keep the entries rendered as links. `[data-v4-directory]` is the mount boundary. `[data-v4-directory-group]` carries the shareable section ID, and `[data-v4-directory-entry]` supplies the current guide link and preview metadata.
- **Category state.** The existing directory controller owns the fragment, pressed category, native mobile selector, result count and empty state. An enhancement can read the current category from the pressed button and listen for input changes. Keep one source of selection state and the server-rendered jump links.
- **Visit notes.** The existing release folio remains independent of the research lab. Its `[data-v4-visit-leaf]` mount leads to the native `#visit-reading-points` disclosure. An approved replacement should control the same disclosure and preserve the body, keyboard path, touch and reduced-motion behaviour.
- **Assets.** Load any later enhancement on its approved route. Review it against the existing performance, no-script and focus checks before integrating it.

## Separate React Bits study

The local visit-preparation Stepper applies the gliding active marker and directional panel change to choosing a branch, checking availability and opening the request form. The adaptation uses original Aastha React and Motion code. The React Bits implementation, styles and assets were used as a behaviour reference and are not redistributed. The study has real links into the local CMS and a static link list when JavaScript is disabled. Its build sits outside Django static paths. [React Bits Stepper](https://reactbits.dev/components/stepper) · [Upstream licence](https://github.com/DavidHDev/react-bits/blob/main/LICENSE.md)

Use the Batch 2 CMS preview on loopback port 8811. From `frontend`, build the study with `vite build labs/visit-stepper --base ./ --outDir ../audit-artifacts/completion-batch-2/visit-study` and serve the result on loopback port 8812. The review ZIP carries the built preview and the recording. The typographic P02 cover remains the release presentation. P01, P03 and Derma Dew retain their independent approval gates.

## Evidence

The Batch 2 package includes matching before and after captures at 1440, 768, 390 and 320 pixels, interaction recordings, content matrices, accessibility and Lighthouse reports, and a Git patch from the Batch 1 checkpoint. The browser script is `tools/verify_studio_v4_batch2.cjs`.
