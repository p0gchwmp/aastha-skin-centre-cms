"""Centralized, CMS-respecting SEO title & meta description resolver (Phases 10.3C & 10.3.2).

Design rules:
1. Never mutate Wagtail revisions or override custom editor-authored metadata.
2. Known legacy/seed titles and descriptions across all 77 release routes are
   upgraded to evidence-backed, GSC & Google-Autocomplete-aligned metadata
   using verified clinic facts only.
3. Never append the brand name twice (`| Aastha Skin | Aastha Skin Centre`).
4. Keep titles <= 65 chars and descriptions ~120-158 chars for mobile SERPs
   (92.7% of Aastha impressions are mobile). Zero superlatives ('best', '#1',
   'guaranteed') or invented procedure prices.
"""

from __future__ import annotations

import re

VERIFIED_DOCTOR_QUAL = "MD Dermatology, Venereology & Leprology"

# Known legacy/seed metadata mapped by normalized path -> upgraded brand-complete title & crisp description.
# Upgrades apply ONLY when stored Wagtail seo_title/search_description is blank OR matches known legacy seeds;
# any custom metadata saved by an editor in Wagtail is preserved verbatim (with double-brand dedupe).
ROUTE_SEO_CATALOG: dict[str, dict[str, object]] = {
    "/": {
        "legacy_titles": {
            "Dermatologist in Jammu",
            "Dermatologist in Jammu | Aastha Skin Centre",
            "Home",
            "Aastha Skin & Dermato-Cosmetic Centre",
        },
        "title": "Skin Clinic & Dermatologist in Jammu | Aastha Skin Centre",
        "legacy_desc_prefixes": ("Consult Dr. Cheena Langer for skin, hair, laser",),
        "description": (
            "Consult Dr. Cheena Langer (MD Dermatology) at Aastha Skin Centre in Karan Nagar "
            "or Paloura, Jammu. View clinic timings, fee and request an appointment."
        ),
    },
    "/dr-cheena-langer/": {
        "legacy_titles": {
            "Dr. Cheena Langer, Dermatologist in Jammu",
            "Dr. Cheena Langer",
            "Dr. Cheena Langer — Dermatologist in Jammu",
        },
        "title": "Dr. Cheena Langer — Dermatologist in Jammu | Aastha",
        "legacy_desc_prefixes": ("Meet Dr. Cheena Langer, dermatologist in Jammu,",),
        "description": (
            "Dr. Cheena Langer is a female MD Dermatologist, laser & hair-transplant specialist "
            "in Jammu at Karan Nagar (11 AM–3 PM) & Paloura (6–8 PM). Confirm slots."
        ),
    },
    "/locations/": {
        "legacy_titles": {"Aastha Skin Centre Locations in Jammu", "Locations", "Clinic Locations"},
        "title": "Skin Clinic Locations in Jammu: Karan Nagar & Paloura | Aastha",
        "legacy_desc_prefixes": ("Find Aastha Skin Centre clinics in Jammu",),
        "description": (
            "Compare Aastha Skin Centre's two Jammu branches—Karan Nagar / Amphalla and "
            "Paloura Chowk—with addresses, consultation timings, Maps and J&K travel tips."
        ),
    },
    "/locations/karan-nagar/": {
        "legacy_titles": {"Dermatologist & Skin Clinic in Karan Nagar, Jammu", "Karan Nagar", "Karan Nagar / Amphalla"},
        "title": "Dermatology Clinic in Karan Nagar, Jammu | Aastha",
        "legacy_desc_prefixes": ("Consult Dr. Cheena Langer at Aastha Skin Centre, Karan Nagar,",),
        "description": (
            "Visit Aastha Skin Centre, Lane 2, Karan Nagar near Amphalla Chowk, Jammu. "
            "Clinic 10 AM–8 PM; Dr. Cheena Langer 11 AM–3 PM (confirm same-day availability)."
        ),
    },
    "/locations/paloura/": {
        "legacy_titles": {"Dermatologist & Skin Clinic in Paloura Chowk, Jammu", "Paloura", "Paloura Chowk"},
        "title": "Skin Clinic in Paloura, Jammu | Aastha",
        "legacy_desc_prefixes": ("Consult Dr. Cheena Langer in Paloura, Jammu,",),
        "description": (
            "Visit Aastha Skin Centre at Paloura Chowk, Jammu (near Rupnagar, Janipur & "
            "Muthi). Dr. Cheena Langer consults 6–8 PM; confirm same-day slots with reception."
        ),
    },
    "/book-appointment/": {
        "legacy_titles": {"Book Dermatologist Appointment in Jammu | Aastha Skin", "Book Appointment", "Request a Consultation"},
        "title": "Book Dermatologist Appointment in Jammu | Aastha",
        "legacy_desc_prefixes": ("Book an appointment", "Request a dermatology", "Book dermatologist"),
        "description": (
            "Request a consultation with Dr. Cheena Langer at Karan Nagar or Paloura, Jammu. "
            "₹500 consultation with 10-day same-concern follow-up; reception confirms slots."
        ),
    },
    "/contact/": {
        "legacy_titles": {"Contact Aastha Skin Centre Jammu | Call & WhatsApp", "Contact", "Contact Us"},
        "title": "Contact Aastha Skin Centre, Jammu | Call & WhatsApp",
        "legacy_desc_prefixes": ("Contact Aastha Skin Centre in Jammu.",),
        "description": (
            "Call 97966 76541 / 70066 13362 or WhatsApp Aastha Skin Centre in Jammu for "
            "same-day doctor timings, directions to Karan Nagar or Paloura, and appointments."
        ),
    },
    "/about/": {
        "legacy_titles": {"About Aastha Skin Centre Jammu | Dr Cheena Langer", "About", "About Us"},
        "title": "About Aastha Skin Centre, Jammu | Dr. Cheena Langer",
        "legacy_desc_prefixes": ("Discover Aastha Skin Centre Jammu,",),
        "description": (
            "Learn about Aastha Skin & Dermato-Cosmetic Centre in Jammu, led by Dr. Cheena "
            "Langer (MD Dermatology) across Karan Nagar and Paloura for skin, hair & laser."
        ),
    },
    "/blog/": {
        "legacy_titles": {"Dermatology Blog in Jammu | Aastha Skin", "The Skin Journal", "Blog"},
        "title": "Skin Journal & Dermatology Guides, Jammu | Aastha",
        "legacy_desc_prefixes": ("Read dedicated dermatologist-reviewed skin and acne articles",),
        "description": (
            "Read dermatologist-reviewed Skin Journal guides from Aastha Skin Centre, Jammu "
            "covering acne types, dark & red marks, oily skin care and when to seek help."
        ),
    },
    "/treatments/": {
        "legacy_titles": {"Skin & Hair Treatments in Jammu", "Treatments", "Dermatology Treatments in Jammu"},
        "title": "Dermatology, Skin & Laser Treatments in Jammu | Aastha",
        "legacy_desc_prefixes": ("Explore dermatologist-led skin, hair, laser, aesthetic",),
        "description": (
            "Browse 52 dermatologist-led skin, hair, laser, aesthetic and minor surgical care "
            "guides in Jammu by Dr. Cheena Langer at Karan Nagar and Paloura clinics."
        ),
    },
    "/conditions/": {
        "legacy_titles": {"Skin & Hair Concerns in Jammu", "Conditions", "Patient Concerns"},
        "title": "Skin & Hair Conditions Treated in Jammu | Aastha",
        "legacy_desc_prefixes": ("Explore skin, hair, scalp and nail concerns treated",),
        "description": (
            "Explore patient-concern guides for acne, pigmentation, hair fall, dandruff, "
            "fungal rashes, eczema, vitiligo and child skin care with Dr. Cheena Langer, Jammu."
        ),
    },
    # --- All 10 Skin Journal Articles ---
    "/blog/acne-like-eruptions/": {
        "legacy_titles": {"Acne-Like Eruptions | Aastha Skin Jammu", "Acne-Like Eruptions"},
        "title": "Acne-Like Eruptions & Folliculitis Guide | Aastha Jammu",
        "legacy_desc_prefixes": ("Folliculitis, perioral dermatitis and hidradenitis",),
        "description": (
            "Folliculitis, perioral dermatitis and rosacea can mimic acne. Learn key clinical "
            "differences and why accurate dermatologist diagnosis matters in Jammu."
        ),
    },
    "/blog/acne-nodules/": {
        "legacy_titles": {"Painful Acne Nodules | Aastha Skin Jammu", "Painful Acne Nodules"},
        "title": "Painful Acne Nodules: Causes & Care | Aastha Jammu",
        "legacy_desc_prefixes": ("Painful acne nodules are deep inflammatory lesions",),
        "description": (
            "Deep, painful acne nodules carry a higher risk of scarring. Learn why squeezing "
            "worsens inflammation and when to see a dermatologist in Jammu early."
        ),
    },
    "/blog/acne-papules/": {
        "legacy_titles": {"Small Red Pimples | Aastha Skin Jammu", "Small Red Pimples"},
        "title": "Acne Papules (Small Red Pimples) Guide | Aastha Jammu",
        "legacy_desc_prefixes": ("Small red pimples may be acne papules",),
        "description": (
            "Understand tender red acne papules, gentle skin care habits that avoid irritation, "
            "and when recurring pimples benefit from dermatologist assessment in Jammu."
        ),
    },
    "/blog/acne-pustules/": {
        "legacy_titles": {"Pus-Filled Pimples | Aastha Skin Jammu", "Pus-Filled Pimples"},
        "title": "Acne Pustules (Pus-Filled Pimples) Care | Aastha Jammu",
        "legacy_desc_prefixes": ("Understand acne pustules, why pus-filled pimples",),
        "description": (
            "Why pus-filled acne pustules form, why popping increases dark marks and scarring, "
            "and when dermatologist-guided acne treatment helps in Jammu."
        ),
    },
    "/blog/blackheads/": {
        "legacy_titles": {"Blackheads | Aastha Skin Jammu", "Blackheads"},
        "title": "Blackheads (Open Comedones): Causes & Care | Aastha",
        "legacy_desc_prefixes": ("Understand why blackheads form,",),
        "description": (
            "Why open comedones (blackheads) appear on the nose and cheeks, why harsh scrubs "
            "worsen pores, and how dermatologist-led acne care is planned in Jammu."
        ),
    },
    "/blog/cystic-acne/": {
        "legacy_titles": {"Deep Cystic Acne | Aastha Skin Jammu", "Deep Cystic Acne"},
        "title": "Deep Cystic Acne: Scarring Risk & Care | Aastha Jammu",
        "legacy_desc_prefixes": ("Deep cystic acne can be painful and scar.",),
        "description": (
            "Deep cystic acne needs timely medical evaluation to calm inflammation and lower "
            "scar risk. Read Dr. Cheena Langer's dermatologist guide for Jammu patients."
        ),
    },
    "/blog/oily-skin-and-acne/": {
        "legacy_titles": {"Oily Skin and Acne | Aastha Skin Jammu", "Oily Skin and Acne"},
        "title": "Oily Skin & Acne Routine Guide | Aastha Skin Jammu",
        "legacy_desc_prefixes": ("Oily skin does not need harsh scrubbing.",),
        "description": (
            "Managing oily, acne-prone skin without over-washing or barrier damage. Practical "
            "non-comedogenic habits and when to consult a dermatologist in Jammu."
        ),
    },
    "/blog/post-acne-dark-marks/": {
        "legacy_titles": {"Post-Acne Dark Marks | Aastha Skin Jammu", "Post-Acne Dark Marks"},
        "title": "Post-Acne Dark Marks (PIH) Guide | Aastha Skin Jammu",
        "legacy_desc_prefixes": ("Post-inflammatory hyperpigmentation can leave",),
        "description": (
            "Flat brown or grey post-acne dark marks (PIH) differ from indented scars. Learn "
            "sun protection, safe skincare and dermatologist options in Jammu."
        ),
    },
    "/blog/post-acne-red-marks/": {
        "legacy_titles": {"Post-Acne Red Marks | Aastha Skin Jammu", "Post-Acne Red Marks"},
        "title": "Post-Acne Red Marks (PIE) Explained | Aastha Jammu",
        "legacy_desc_prefixes": ("Flat red or pink marks after acne are not always",),
        "description": (
            "Flat pink or red marks after pimples (post-inflammatory erythema) often fade "
            "differently from dark spots. Learn dermatologist-guided care in Jammu."
        ),
    },
    "/blog/whiteheads/": {
        "legacy_titles": {"Whiteheads | Aastha Skin Jammu", "Whiteheads"},
        "title": "Whiteheads (Closed Comedones): Care Guide | Aastha",
        "legacy_desc_prefixes": ("Learn what whiteheads are,",),
        "description": (
            "Understand stubborn skin-coloured whiteheads (closed comedones), pore-clogging "
            "triggers and how dermatologist-led acne treatment is planned in Jammu."
        ),
    },
    # --- High-Demand & Complete 52 Treatment Guides ---
    "/treatments/laser-hair-reduction/": {
        "legacy_titles": {"Laser Hair Reduction in Jammu", "Laser Hair Reduction"},
        "title": "Laser Hair Removal & Reduction in Jammu | Aastha",
        "legacy_desc_prefixes": ("Explore laser hair reduction in Jammu",),
        "description": (
            "Dermatologist-supervised laser hair removal & reduction in Jammu with Dr. Cheena "
            "Langer. Review facial/body suitability, session planning and safety."
        ),
    },
    "/treatments/acne-scar-treatment/": {
        "legacy_titles": {"Acne Scar Treatment in Jammu", "Acne Scar Treatment"},
        "title": "Acne Scar Treatment in Jammu | Aastha Skin Centre",
        "legacy_desc_prefixes": ("Explore personalised acne scar treatment in Jammu",),
        "description": (
            "Acne scar treatment in Jammu with Dr. Cheena Langer (MD Dermatology): MNRF, "
            "fractional CO2, subcision & peels matched to your scar type at two clinics."
        ),
    },
    "/treatments/acne-treatment/": {
        "legacy_titles": {"Acne Treatment in Jammu", "Acne Treatment"},
        "title": "Acne & Pimple Treatment in Jammu | Aastha Skin Centre",
        "legacy_desc_prefixes": ("Consult Dr. Cheena Langer for personalised acne treatment",),
        "description": (
            "Dermatologist-led acne and pimple treatment in Jammu for whiteheads, hormonal "
            "breakouts and cystic acne with Dr. Cheena Langer at Karan Nagar or Paloura."
        ),
    },
    "/treatments/hydrafacial-medifacial/": {
        "legacy_titles": {"Hydrafacial & Medifacial Treatment in Jammu", "Hydrafacial & Medifacial"},
        "title": "Hydrafacial & Medifacial in Jammu | Aastha Skin Centre",
        "legacy_desc_prefixes": ("Explore dermatologist-led Hydrafacial and medifacial",),
        "description": (
            "Dermatologist-guided Hydrafacial & medifacial in Jammu for dullness, clogged "
            "pores and hydration at Karan Nagar & Paloura. Consultation-led planning."
        ),
    },
    "/treatments/mnrf-treatment/": {
        "legacy_titles": {
            "MNRF Treatment in Jammu",
            "MNRF Treatment for Acne Scars in Jammu",
            "MNRF Treatment",
        },
        "title": "MNRF Treatment in Jammu for Scars & Pores | Aastha",
        "legacy_desc_prefixes": ("Explore dermatologist-led MNRF treatment", "Explore MNRF", "Learn about MNRF"),
        "description": (
            "Dermatologist-led MNRF (microneedling radiofrequency) in Jammu for acne scars, "
            "enlarged pores and uneven texture at Karan Nagar & Paloura. Book assessment."
        ),
    },
    "/treatments/prp-gfc-hair-treatment/": {
        "legacy_titles": {"PRP & GFC Hair Treatment in Jammu", "PRP & GFC Hair Treatment"},
        "title": "PRP & GFC Hair Treatment in Jammu | Aastha Skin Centre",
        "legacy_desc_prefixes": ("Explore PRP and GFC hair treatment in Jammu",),
        "description": (
            "Dermatologist-supervised PRP and GFC hair thinning treatment in Jammu with Dr. "
            "Cheena Langer. Understand scalp diagnosis, candidacy, sessions & follow-up."
        ),
    },
    "/treatments/hair-transplant/": {
        "legacy_titles": {"Hair Transplant in Jammu", "Hair Transplant"},
        "title": "Hair Transplant in Jammu | Dr. Cheena Langer | Aastha",
        "legacy_desc_prefixes": ("Explore diagnosis-led hair transplant", "Explore hair transplant", "Consult Dr. Cheena Langer for hair transplant"),
        "description": (
            "Dermatologist-led hair transplant assessment and FUE planning in Jammu with Dr. "
            "Cheena Langer. Review candidacy, donor evaluation, recovery and follow-up."
        ),
    },
    "/treatments/hair-fall-treatment/": {
        "legacy_titles": {"Hair Fall Treatment in Jammu", "Hair Fall Treatment"},
        "title": "Hair Fall & Hair Loss Treatment in Jammu | Aastha",
        "legacy_desc_prefixes": ("Consult Dr. Cheena Langer for personalised hair fall",),
        "description": (
            "Diagnosis-first hair fall and pattern hair-loss treatment in Jammu with Dr. Cheena "
            "Langer: scalp evaluation, medical therapy, PRP & GFC at two branches."
        ),
    },
    "/treatments/laser-tattoo-removal/": {
        "legacy_titles": {"Laser Tattoo Removal in Jammu", "Laser Tattoo Removal"},
        "title": "Laser Tattoo Removal in Jammu | Aastha Skin Centre",
        "legacy_desc_prefixes": ("Explore dermatologist-led laser tattoo removal",),
        "description": (
            "Q-switched laser tattoo removal in Jammu supervised by Dr. Cheena Langer for "
            "Indian skin types. Understand colour response, session spacing & aftercare."
        ),
    },
    "/treatments/paediatric-dermatology/": {
        "legacy_titles": {"Paediatric Dermatology in Jammu", "Paediatric Dermatology"},
        "title": "Child Skin Specialist & Paediatric Dermatology, Jammu | Aastha",
        "legacy_desc_prefixes": ("Consult Dr. Cheena Langer for eczema, rashes, infections",),
        "description": (
            "Dedicated child skin specialist care in Jammu with Dr. Cheena Langer for infant "
            "eczema, rashes, molluscum, fungal infections & warts at Karan Nagar/Paloura."
        ),
    },
    "/treatments/pigmentation-treatment/": {
        "legacy_titles": {"Pigmentation Treatment in Jammu", "Pigmentation Treatment"},
        "title": "Pigmentation & Dark Spots Treatment in Jammu | Aastha",
        "legacy_desc_prefixes": ("Consult Dr. Cheena Langer for melasma, post-acne marks",),
        "description": (
            "Dermatologist-led pigmentation treatment in Jammu for melasma, sun spots & "
            "post-acne marks: medical creams, peels & Q-switched laser after assessment."
        ),
    },
    "/treatments/melasma-treatment/": {
        "legacy_titles": {"Melasma Treatment in Jammu", "Melasma Treatment"},
        "title": "Melasma (Jhaiya) Treatment in Jammu | Aastha Skin Centre",
        "legacy_desc_prefixes": ("Consult Dr. Cheena Langer for personalised melasma",),
        "description": (
            "Safe, diagnosis-led melasma treatment in Jammu with Dr. Cheena Langer. Avoid "
            "steroid-cream rebound with tailored topicals, sun care & procedural options."
        ),
    },
    "/treatments/fungal-infection-treatment/": {
        "legacy_titles": {"Fungal Infection Treatment in Jammu", "Fungal Infection Treatment"},
        "title": "Fungal Infection & Ringworm Treatment in Jammu | Aastha",
        "legacy_desc_prefixes": ("Consult Dr. Cheena Langer for ringworm, jock itch",),
        "description": (
            "Dermatologist care for recurrent ringworm, jock itch, steroid-modified tinea and "
            "nail fungal infections in Jammu at Karan Nagar and Paloura clinics."
        ),
    },
    "/treatments/seborrheic-dermatitis-dandruff/": {
        "legacy_titles": {"Seborrheic Dermatitis & Dandruff Treatment in Jammu", "Seborrheic Dermatitis & Dandruff"},
        "title": "Dandruff & Seborrheic Dermatitis Treatment, Jammu | Aastha",
        "legacy_desc_prefixes": ("Get dermatologist-led care for dandruff, itchy scalp",),
        "description": (
            "Medical treatment for persistent dandruff, itchy flaky scalp and facial "
            "seborrheic dermatitis in Jammu with Dr. Cheena Langer at Karan Nagar or Paloura."
        ),
    },
    "/treatments/eczema-atopic-dermatitis-treatment/": {
        "legacy_titles": {"Eczema & Atopic Dermatitis Treatment in Jammu", "Eczema & Atopic Dermatitis Treatment"},
        "title": "Eczema & Atopic Dermatitis Treatment in Jammu | Aastha",
        "legacy_desc_prefixes": ("Get dermatologist-led eczema and atopic dermatitis",),
        "description": (
            "Dermatologist-led eczema and atopic dermatitis care for children and adults in "
            "Jammu: flare control, barrier repair & trigger planning with Dr. Cheena Langer."
        ),
    },
    "/treatments/vitiligo-treatment/": {
        "legacy_titles": {"Vitiligo Treatment in Jammu", "Vitiligo Treatment"},
        "title": "Vitiligo (Safed Daag) Treatment in Jammu | Aastha",
        "legacy_desc_prefixes": ("Get dermatologist-led vitiligo diagnosis and treatment",),
        "description": (
            "Evidence-based vitiligo diagnosis and medical management in Jammu with Dr. "
            "Cheena Langer. Understand stability assessment, long-term care & follow-up."
        ),
    },
    "/treatments/psoriasis-treatment/": {
        "legacy_titles": {"Psoriasis Treatment in Jammu", "Psoriasis Treatment"},
        "title": "Psoriasis Treatment (Skin, Scalp & Nails) Jammu | Aastha",
        "legacy_desc_prefixes": ("Get dermatologist-led psoriasis care for skin, scalp",),
        "description": (
            "Long-term dermatologist care for plaque, scalp and nail psoriasis in Jammu with "
            "Dr. Cheena Langer at Karan Nagar and Paloura. Evidence-based flare control."
        ),
    },
    "/treatments/chemical-peels/": {
        "legacy_titles": {"Chemical Peel Treatment in Jammu", "Chemical Peels"},
        "title": "Chemical Peel Treatment in Jammu | Aastha Skin Centre",
        "legacy_desc_prefixes": ("Explore dermatologist-led chemical peels for acne,",),
        "description": (
            "Dermatologist-selected chemical peels in Jammu for active acne, tanning, dark "
            "marks and uneven tone at Karan Nagar & Paloura. Consultation-guided strength."
        ),
    },
    "/treatments/fractional-co2-laser/": {
        "legacy_titles": {"Fractional CO₂ Laser Treatment in Jammu", "Fractional CO2 Laser"},
        "title": "Fractional CO2 Laser Treatment in Jammu | Aastha",
        "legacy_desc_prefixes": ("Explore fractional CO2 laser treatment for selected",),
        "description": (
            "Fractional CO2 laser resurfacing in Jammu with Dr. Cheena Langer for indented "
            "acne scars and texture. Understand downtime, Indian-skin safety & aftercare."
        ),
    },
    "/treatments/q-switched-laser-toning/": {
        "legacy_titles": {"Q-Switched Laser & Laser Toning in Jammu", "Q-Switched Laser & Laser Toning"},
        "title": "Q-Switched Laser Toning in Jammu | Aastha Skin Centre",
        "legacy_desc_prefixes": ("Explore dermatologist-led Q-switched laser and laser toning",),
        "description": (
            "Dermatologist-supervised Q-switched Nd:YAG laser toning in Jammu for selected "
            "pigmentation, uneven tone & sun spots at Karan Nagar and Paloura clinics."
        ),
    },
    "/treatments/dark-circles-under-eye-treatment/": {
        "legacy_titles": {"Dark Circles & Under-Eye Treatment in Jammu", "Dark Circles & Under-Eye Treatment"},
        "title": "Dark Circles & Under-Eye Treatment in Jammu | Aastha",
        "legacy_desc_prefixes": ("Get dermatologist-led treatment for dark circles,",),
        "description": (
            "Diagnosis-led under-eye dark circles treatment in Jammu distinguishing pigment, "
            "hollowing and vascular causes with Dr. Cheena Langer at two Jammu clinics."
        ),
    },
    "/treatments/white-hair-removal/": {
        "legacy_titles": {"White & Grey Hair Removal in Jammu", "White & Grey Hair Removal"},
        "title": "White & Grey Facial Hair Removal in Jammu | Aastha",
        "legacy_desc_prefixes": ("Get dermatologist-led assessment for unwanted white",),
        "description": (
            "Why standard lasers miss white or grey facial hair and how dermatologist-led "
            "electrolysis or mixed-hair planning works in Jammu with Dr. Cheena Langer."
        ),
    },
    "/treatments/wart-mole-skin-tag-removal/": {
        "legacy_titles": {"Wart, Mole & Skin Tag Removal in Jammu", "Wart, Mole & Skin Tag Removal"},
        "title": "Wart, Mole & Skin Tag Removal in Jammu | Aastha",
        "legacy_desc_prefixes": ("Consult Dr. Cheena Langer for wart, mole and skin-tag",),
        "description": (
            "Safe dermatologist diagnosis and minor procedural removal of viral warts, moles "
            "and skin tags in Jammu with Dr. Cheena Langer at Karan Nagar or Paloura."
        ),
    },
    "/treatments/botulinum-toxin-dermal-fillers/": {
        "legacy_titles": {"Botulinum Toxin & Dermal Fillers in Jammu", "Botulinum Toxin & Dermal Fillers"},
        "title": "Botulinum Toxin & Dermal Fillers in Jammu | Aastha",
        "legacy_desc_prefixes": ("Explore botulinum toxin and dermal filler treatments",),
        "description": (
            "Dermatologist-performed botulinum toxin and dermal filler consultations in Jammu "
            "with Dr. Cheena Langer focused on natural facial balance & clinical safety."
        ),
    },
    "/treatments/hifu-treatment/": {
        "legacy_titles": {"HIFU Treatment in Jammu", "HIFU Treatment"},
        "title": "HIFU Non-Surgical Skin Lifting in Jammu | Aastha",
        "legacy_desc_prefixes": ("Explore dermatologist-led HIFU treatment for selected",),
        "description": (
            "Dermatologist-evaluated HIFU ultrasound skin tightening in Jammu for mild-to-"
            "moderate facial and jawline laxity. Review candidacy, limits & expectations."
        ),
    },
    "/treatments/rf-skin-tightening/": {
        "legacy_titles": {"RF Skin Tightening in Jammu", "RF Skin Tightening"},
        "title": "RF Skin Tightening Treatment in Jammu | Aastha",
        "legacy_desc_prefixes": ("Explore dermatologist-led RF skin tightening for selected",),
        "description": (
            "Non-invasive radiofrequency (RF) skin tightening in Jammu with Dr. Cheena Langer "
            "for early facial and neck laxity. Understand sessions & realistic results."
        ),
    },
    "/treatments/hifu-rf-skin-tightening/": {
        "legacy_titles": {"HIFU & RF Skin Tightening in Jammu", "HIFU & RF Skin Tightening"},
        "title": "HIFU vs RF Skin Tightening in Jammu | Aastha Skin Centre",
        "legacy_desc_prefixes": ("Compare dermatologist-led HIFU and radiofrequency",),
        "description": (
            "Compare dermatologist-led HIFU and RF skin-tightening options in Jammu: how "
            "depth, candidacy, downtime and realistic outcomes differ after assessment."
        ),
    },
    "/treatments/alopecia-areata-treatment/": {
        "legacy_titles": {"Alopecia Areata Treatment in Jammu", "Alopecia Areata Treatment"},
        "title": "Alopecia Areata (Patchy Hair Loss) Care, Jammu | Aastha",
        "legacy_desc_prefixes": ("Get dermatologist-led care for sudden patchy hair loss",),
        "description": (
            "Prompt dermatologist evaluation for sudden coin-sized patchy hair loss (alopecia "
            "areata) on scalp or beard in Jammu with Dr. Cheena Langer."
        ),
    },
    "/treatments/black-neck-acanthosis-nigricans-treatment/": {
        "legacy_titles": {"Black Neck & Acanthosis Nigricans Treatment in Jammu", "Black Neck & Acanthosis Nigricans"},
        "title": "Black Neck & Acanthosis Nigricans Care, Jammu | Aastha",
        "legacy_desc_prefixes": ("Get dermatologist-led treatment for black neck",),
        "description": (
            "Medical dermatology evaluation for darkened, velvety neck or underarm skin "
            "(acanthosis nigricans) in Jammu, including metabolic-factor guidance & care."
        ),
    },
    "/treatments/chickenpox-scar-treatment/": {
        "legacy_titles": {"Chickenpox Scar Treatment in Jammu", "Chickenpox Scar Treatment"},
        "title": "Chickenpox Scar Treatment in Jammu | Aastha Skin Centre",
        "legacy_desc_prefixes": ("Get dermatologist-led treatment for indented chickenpox",),
        "description": (
            "Dermatologist-planned options for indented chickenpox scars in Jammu including "
            "MNRF, fractional laser and targeted revision with Dr. Cheena Langer."
        ),
    },
    "/treatments/contact-dermatitis-treatment/": {
        "legacy_titles": {"Contact Dermatitis Treatment in Jammu", "Contact Dermatitis Treatment"},
        "title": "Contact Dermatitis & Allergy Rash Care, Jammu | Aastha",
        "legacy_desc_prefixes": ("Get dermatologist-led care for allergic and irritant",),
        "description": (
            "Identify and treat allergic or irritant contact dermatitis from hair dye, metals "
            "or cosmetics with Dr. Cheena Langer at Karan Nagar & Paloura, Jammu."
        ),
    },
    "/treatments/corn-removal-treatment/": {
        "legacy_titles": {"Corn Removal Treatment in Jammu", "Corn Removal Treatment"},
        "title": "Foot Corn Treatment & Removal in Jammu | Aastha",
        "legacy_desc_prefixes": ("Get dermatologist-led diagnosis and treatment for painful",),
        "description": (
            "Accurate dermatologist diagnosis distinguishing painful foot corns from plantar "
            "warts in Jammu, with safe removal and pressure-prevention advice."
        ),
    },
    "/treatments/cryolipolysis-body-contouring/": {
        "legacy_titles": {"Cryolipolysis & Body Contouring in Jammu", "Cryolipolysis & Body Contouring"},
        "title": "Cryolipolysis Body Contouring in Jammu | Aastha",
        "legacy_desc_prefixes": ("Explore dermatologist-led cryolipolysis for selected",),
        "description": (
            "Dermatologist-assessed non-surgical cryolipolysis in Jammu for stubborn localised "
            "fat pockets. Learn suitability, safety limits & realistic contouring."
        ),
    },
    "/treatments/cyst-lipoma-removal/": {
        "legacy_titles": {"Cyst & Lipoma Removal in Jammu", "Cyst & Lipoma Removal"},
        "title": "Sebaceous Cyst & Lipoma Removal in Jammu | Aastha",
        "legacy_desc_prefixes": ("Consult Dr. Cheena Langer for cyst and lipoma",),
        "description": (
            "Minor dermato-surgical assessment and removal of sebaceous cysts and lipomas in "
            "Jammu by Dr. Cheena Langer with focus on complete excision and healing."
        ),
    },
    "/treatments/dark-lips-treatment/": {
        "legacy_titles": {"Dark Lips & Lip Pigmentation Treatment in Jammu", "Dark Lips Treatment"},
        "title": "Dark Lips & Lip Pigmentation Care in Jammu | Aastha",
        "legacy_desc_prefixes": ("Get dermatologist-led treatment for dark, dry or pigmented",),
        "description": (
            "Dermatologist assessment for lip darkening and pigmentation in Jammu—checking "
            "sun exposure, allergies or lifestyle factors before recommending care."
        ),
    },
    "/treatments/dpn-seborrheic-keratosis-removal/": {
        "legacy_titles": {"DPN & Seborrheic Keratosis Removal in Jammu", "DPN & Seborrheic Keratosis Removal"},
        "title": "DPN & Seborrheic Keratosis Removal, Jammu | Aastha",
        "legacy_desc_prefixes": ("Consult Dr. Cheena Langer for DPN and seborrheic",),
        "description": (
            "Safe dermatologist removal of small brown facial bumps (DPN) and seborrheic "
            "keratoses in Jammu with Dr. Cheena Langer at Karan Nagar or Paloura."
        ),
    },
    "/treatments/freckles-treatment/": {
        "legacy_titles": {"Freckles & Sun Spots Treatment in Jammu", "Freckles Treatment"},
        "title": "Freckles & Sun Spots Treatment in Jammu | Aastha",
        "legacy_desc_prefixes": ("Get dermatologist-led treatment for freckles and sun",),
        "description": (
            "Dermatologist-led assessment and care for facial freckles and solar lentigines "
            "in Jammu using sun protection, medical topicals and targeted light/laser."
        ),
    },
    "/treatments/ingrown-toenail-nail-surgery/": {
        "legacy_titles": {"Ingrown Toenail Treatment & Nail Surgery in Jammu", "Ingrown Toenail & Nail Surgery"},
        "title": "Ingrown Toenail Treatment & Nail Surgery, Jammu | Aastha",
        "legacy_desc_prefixes": ("Consult Dr. Cheena Langer for ingrown toenail",),
        "description": (
            "Medical and minor nail-surgery care for painful, recurring ingrown toenails in "
            "Jammu with Dr. Cheena Langer at Karan Nagar and Paloura clinics."
        ),
    },
    "/treatments/ipl-photofacial/": {
        "legacy_titles": {"IPL Photofacial Treatment in Jammu", "IPL Photofacial"},
        "title": "IPL Photofacial for Redness & Sun Spots, Jammu | Aastha",
        "legacy_desc_prefixes": ("Explore dermatologist-led IPL photofacial treatment",),
        "description": (
            "Dermatologist-guided IPL photofacial in Jammu for facial redness, visible "
            "capillaries and selected sun spots—screened carefully for Indian skin safety."
        ),
    },
    "/treatments/keloid-hypertrophic-scar-treatment/": {
        "legacy_titles": {"Keloid & Hypertrophic Scar Treatment in Jammu", "Keloid & Hypertrophic Scar Treatment"},
        "title": "Keloid & Raised Scar Treatment in Jammu | Aastha",
        "legacy_desc_prefixes": ("Get dermatologist-led care for raised, itchy or painful",),
        "description": (
            "Evidence-based dermatologist treatment for raised, itchy or painful keloid and "
            "hypertrophic scars in Jammu to flatten tissue and reduce recurrence."
        ),
    },
    "/treatments/lichen-planus-treatment/": {
        "legacy_titles": {"Lichen Planus Treatment in Jammu", "Lichen Planus Treatment"},
        "title": "Lichen Planus Treatment in Jammu | Aastha Skin Centre",
        "legacy_desc_prefixes": ("Get dermatologist-led care for skin, oral, scalp, nail",),
        "description": (
            "Dermatologist diagnosis and management of skin, oral, scalp and nail lichen "
            "planus in Jammu with Dr. Cheena Langer at Karan Nagar and Paloura."
        ),
    },
    "/treatments/molluscum-contagiosum-treatment/": {
        "legacy_titles": {"Molluscum Contagiosum Treatment in Jammu", "Molluscum Contagiosum Treatment"},
        "title": "Molluscum Contagiosum Care (Kids & Adults) Jammu | Aastha",
        "legacy_desc_prefixes": ("Get dermatologist-led treatment for molluscum contagiosum",),
        "description": (
            "Gentle dermatologist care for pearly viral molluscum bumps in children and "
            "adults in Jammu—preventing spread while avoiding unnecessary scarring."
        ),
    },
    "/treatments/rosacea-treatment/": {
        "legacy_titles": {"Rosacea Treatment in Jammu", "Rosacea Treatment"},
        "title": "Rosacea & Facial Redness Treatment in Jammu | Aastha",
        "legacy_desc_prefixes": ("Get dermatologist-led care for facial redness, flushing",),
        "description": (
            "Dermatologist care for facial flushing, persistent redness, sensitive skin and "
            "rosacea bumps in Jammu with trigger mapping and gentle medical therapy."
        ),
    },
    "/treatments/scabies-treatment/": {
        "legacy_titles": {"Scabies Treatment in Jammu", "Scabies Treatment"},
        "title": "Scabies & Night-Itch Rash Treatment in Jammu | Aastha",
        "legacy_desc_prefixes": ("Get dermatologist-led scabies diagnosis and treatment",),
        "description": (
            "Accurate dermatologist diagnosis and complete household-contact treatment plans "
            "for intensely itchy scabies rashes in Jammu at Karan Nagar or Paloura."
        ),
    },
    "/treatments/skin-abscess-incision-drainage/": {
        "legacy_titles": {"Skin Abscess & Incision and Drainage in Jammu", "Skin Abscess & Incision and Drainage"},
        "title": "Skin Abscess & Boil Drainage Treatment, Jammu | Aastha",
        "legacy_desc_prefixes": ("Consult Dr. Cheena Langer for skin abscess, boil",),
        "description": (
            "Safe dermatologist assessment and sterile incision-and-drainage care for painful "
            "skin abscesses and recurrent boils in Jammu with Dr. Cheena Langer."
        ),
    },
    "/treatments/skin-allergy-treatment/": {
        "legacy_titles": {"Skin Allergy Treatment in Jammu", "Skin Allergy Treatment"},
        "title": "Skin Allergy & Itchy Rash Treatment in Jammu | Aastha",
        "legacy_desc_prefixes": ("Consult Dr. Cheena Langer for eczema, contact dermatitis,",),
        "description": (
            "Dermatologist evaluation for acute and recurring skin allergies, itchy rashes, "
            "hives and dermatitis in Jammu at Karan Nagar and Paloura clinics."
        ),
    },
    "/treatments/skin-biopsy/": {
        "legacy_titles": {"Skin Biopsy in Jammu", "Skin Biopsy"},
        "title": "Skin Biopsy & Diagnostic Dermatology in Jammu | Aastha",
        "legacy_desc_prefixes": ("Consult Dr. Cheena Langer for skin biopsy of suspicious",),
        "description": (
            "Dermatologist-performed punch or excision skin biopsy in Jammu for uncertain "
            "rashes, chronic lesions or suspicious growths requiring confirmed diagnosis."
        ),
    },
    "/treatments/skin-cancer-screening/": {
        "legacy_titles": {"Skin Cancer Screening in Jammu", "Skin Cancer Screening"},
        "title": "Skin Cancer Screening & Mole Check in Jammu | Aastha",
        "legacy_desc_prefixes": ("Book dermatologist-led skin cancer screening",),
        "description": (
            "Thorough dermatologist assessment for changing moles, non-healing sores or "
            "suspicious skin growths in Jammu with Dr. Cheena Langer."
        ),
    },
    "/treatments/sti-std-treatment/": {
        "legacy_titles": {"STI & STD Treatment in Jammu", "STI & STD Treatment"},
        "title": "Confidential STI & Genital Dermatology, Jammu | Aastha",
        "legacy_desc_prefixes": ("Confidential dermatologist-led STI and genital skin",),
        "description": (
            "Private, respectful dermatologist-venereologist assessment for genital skin "
            "concerns and STIs in Jammu with Dr. Cheena Langer (MD DVL)."
        ),
    },
    "/treatments/sun-damage-treatment/": {
        "legacy_titles": {"Sun Damage Treatment in Jammu", "Sun Damage Treatment"},
        "title": "Sun Damage & Tanning Treatment in Jammu | Aastha",
        "legacy_desc_prefixes": ("Get dermatologist-led sun damage treatment in Jammu",),
        "description": (
            "Dermatologist care for chronic sun tanning, photoageing, rough texture and dark "
            "sun spots in Jammu with tailored medical skincare and procedures."
        ),
    },
    "/treatments/urticaria-hives-treatment/": {
        "legacy_titles": {"Urticaria & Hives Treatment in Jammu", "Urticaria & Hives Treatment"},
        "title": "Urticaria & Hives Treatment in Jammu | Aastha Skin Centre",
        "legacy_desc_prefixes": ("Get dermatologist-led care for recurrent hives, itching",),
        "description": (
            "Dermatologist evaluation and structured medical control for acute or chronic "
            "urticaria (itchy hives) and swelling episodes in Jammu with Dr. Cheena Langer."
        ),
    },
    "/treatments/xanthelasma-removal/": {
        "legacy_titles": {"Xanthelasma Treatment & Removal in Jammu", "Xanthelasma Removal"},
        "title": "Xanthelasma (Eyelid Deposits) Removal, Jammu | Aastha",
        "legacy_desc_prefixes": ("Get dermatologist-led assessment and treatment for yellow",),
        "description": (
            "Careful dermatologist evaluation and removal planning for yellowish eyelid "
            "xanthelasma plaques in Jammu, including lipid-check guidance."
        ),
    },
    "/medical-disclaimer/": {
        "legacy_titles": {"Medical Disclaimer"},
        "title": "Medical Editorial Policy & Disclaimer | Aastha Jammu",
        "legacy_desc_prefixes": ("Read the medical-information and treatment-results",),
        "description": (
            "Read Aastha Skin Centre's medical editorial policy, clinician review standards "
            "and patient-information disclaimer for Jammu dermatology guides."
        ),
    },
    "/privacy-policy/": {
        "legacy_titles": {"Privacy Policy"},
        "title": "Patient & Website Privacy Policy | Aastha Skin Centre",
        "legacy_desc_prefixes": ("Read the website and appointment-request privacy policy",),
        "description": (
            "Read how Aastha Skin & Dermato-Cosmetic Centre protects visitor privacy, "
            "consent-based appointment requests and zero-PII website analytics."
        ),
    },
    "/terms-and-conditions/": {
        "legacy_titles": {"Terms & Conditions"},
        "title": "Website & Consultation Terms | Aastha Skin Centre Jammu",
        "legacy_desc_prefixes": ("Read the website-use and appointment-request terms",),
        "description": (
            "Review website-use terms, appointment-request confirmation policy and clinic "
            "guidelines for Aastha Skin & Dermato-Cosmetic Centre, Jammu."
        ),
    },
}

_TRAILING_BRAND_RE = re.compile(
    r"\s*(?:\||—|–|-)\s*Aastha(?:\s+Skin(?:\s+(?:Centre|Clinic|Jammu|&\s*Dermato-Cosmetic\s+Centre))?)?\s*$",
    re.IGNORECASE,
)


def _norm_path(page, request=None) -> str:
    raw = ""
    if page is not None:
        try:
            raw = page.get_url(request=request) or getattr(page, "url", "") or ""
        except Exception:
            raw = getattr(page, "url", "") or ""
    if not raw and request is not None:
        raw = getattr(request, "path", "") or "/"
    if not raw:
        return "/"
    if "://" in raw:
        raw = "/" + raw.split("://", 1)[1].split("/", 1)[-1]
    if not raw.startswith("/"):
        raw = "/" + raw
    if not raw.endswith("/"):
        raw += "/"
    return raw


def _format_brand_title(base_title: str, short_name: str) -> str:
    """Attach a single brand suffix cleanly without duplicating 'Aastha' or exceeding 65 chars."""

    cleaned = re.sub(r"\s+", " ", (base_title or "")).strip()
    if not cleaned:
        return short_name or "Aastha Skin Centre"

    stripped = _TRAILING_BRAND_RE.sub("", cleaned).strip()
    brand_full = (short_name or "Aastha Skin Centre").strip()

    if re.search(r"\baastha\b", stripped, re.IGNORECASE):
        return stripped

    candidate_full = f"{stripped} | {brand_full}"
    if len(candidate_full) <= 65:
        return candidate_full

    candidate_short = f"{stripped} | Aastha"
    if len(candidate_short) <= 65:
        return candidate_short

    max_base = 65 - len(" | Aastha")
    shortened = stripped[:max_base].rsplit(" ", 1)[0].rstrip(" ,:-|–—")
    return f"{shortened} | Aastha" if shortened else candidate_short


def resolve_page_title(page, site_settings, request=None) -> str:
    """Return a crisp, deduplicated browser `<title>` for any public Wagtail page."""

    short_name = getattr(site_settings, "short_name", "") or "Aastha Skin Centre"
    if page is None:
        req_path = _norm_path(None, request)
        if req_path == "/search/":
            return "Search Treatments & Guides | Aastha Skin Centre"
        return f"Skin Clinic & Dermatologist in Jammu | {short_name}"

    path = _norm_path(page, request)
    raw_seo = (getattr(page, "seo_title", "") or "").strip()
    raw_title = (getattr(page, "title", "") or "").strip()
    effective = raw_seo or raw_title

    spec = ROUTE_SEO_CATALOG.get(path)
    if spec:
        legacy_set = {item.casefold() for item in spec.get("legacy_titles", ())}
        stripped_eff = _TRAILING_BRAND_RE.sub("", effective).strip().casefold()
        if not raw_seo or effective.casefold() in legacy_set or stripped_eff in legacy_set:
            return str(spec["title"])

    return _format_brand_title(effective, short_name)


def resolve_meta_description(page, site_settings, request=None) -> str:
    """Return a concise, accurate meta description respecting custom Wagtail edits."""

    default_desc = (
        getattr(site_settings, "default_meta_description", "")
        or "Dermatologist-led skin, hair and laser care in Jammu at Aastha Skin Centre."
    ).strip()
    if page is None:
        req_path = _norm_path(None, request)
        if req_path == "/search/":
            return (
                "Search 52 dermatologist-reviewed skin, hair and laser treatment guides, "
                "Skin Journal articles and Jammu clinic details at Aastha Skin Centre."
            )
        return default_desc

    path = _norm_path(page, request)
    raw_desc = (getattr(page, "search_description", "") or "").strip()
    spec = ROUTE_SEO_CATALOG.get(path)
    if spec:
        prefixes = tuple(spec.get("legacy_desc_prefixes", ()))
        if not raw_desc or any(raw_desc.startswith(prefix) for prefix in prefixes):
            return str(spec["description"])

    return raw_desc or (getattr(page, "introduction", "") or "").strip() or default_desc
