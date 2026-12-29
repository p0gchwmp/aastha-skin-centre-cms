"""Phase 10.3.2 — Curated Dermatology Topic-Cluster Internal Linking Architecture.

Connects all 52 treatment guides and 10 Skin Journal articles into coherent topical
clusters (Acne & Scars, Hair & Scalp, Pigmentation & Melasma, Laser Care, Aesthetic &
Tightening, Medical/Paediatric/Surgical) without modifying clinical paragraphs or
linking to held /areas/* routes.
"""

from __future__ import annotations

CLUSTERS: tuple[dict[str, object], ...] = (
    {
        "key": "acne-scars",
        "label": "Acne, marks & scar care",
        "hub_url": "/treatments/?concern=acne",
        "hub_label": "Explore all acne & scar guides",
        "slugs": (
            "acne-treatment",
            "acne-scar-treatment",
            "mnrf-treatment",
            "fractional-co2-laser",
            "chemical-peels",
            "keloid-hypertrophic-scar-treatment",
            "chickenpox-scar-treatment",
            "cystic-acne",
            "acne-nodules",
            "acne-pustules",
            "acne-papules",
            "blackheads",
            "whiteheads",
            "oily-skin-and-acne",
            "post-acne-dark-marks",
            "post-acne-red-marks",
            "acne-like-eruptions",
        ),
        "featured_links": (
            ("/treatments/acne-treatment/", "Acne & Pimple Treatment in Jammu"),
            ("/treatments/acne-scar-treatment/", "Acne Scar Treatment in Jammu"),
            ("/treatments/mnrf-treatment/", "MNRF Treatment for Scars & Pores"),
            ("/treatments/fractional-co2-laser/", "Fractional CO2 Laser Resurfacing"),
            ("/blog/post-acne-dark-marks/", "Post-Acne Dark Marks (PIH) Guide"),
            ("/blog/cystic-acne/", "Deep Cystic Acne Guide"),
        ),
    },
    {
        "key": "hair-scalp",
        "label": "Hair fall, scalp & restoration",
        "hub_url": "/treatments/?concern=hair",
        "hub_label": "Explore all hair & scalp guides",
        "slugs": (
            "hair-fall-treatment",
            "prp-gfc-hair-treatment",
            "hair-transplant",
            "alopecia-areata-treatment",
            "seborrheic-dermatitis-dandruff",
        ),
        "featured_links": (
            ("/treatments/hair-fall-treatment/", "Hair Fall & Hair Loss Treatment"),
            ("/treatments/prp-gfc-hair-treatment/", "PRP & GFC Hair Treatment"),
            ("/treatments/hair-transplant/", "Hair Transplant Assessment in Jammu"),
            ("/treatments/seborrheic-dermatitis-dandruff/", "Dandruff & Seborrheic Dermatitis"),
            ("/treatments/alopecia-areata-treatment/", "Alopecia Areata (Patchy Hair Loss)"),
        ),
    },
    {
        "key": "pigmentation",
        "label": "Pigmentation, melasma & tone",
        "hub_url": "/treatments/?concern=pigmentation",
        "hub_label": "Explore all pigmentation guides",
        "slugs": (
            "pigmentation-treatment",
            "melasma-treatment",
            "q-switched-laser-toning",
            "freckles-treatment",
            "dark-circles-under-eye-treatment",
            "dark-lips-treatment",
            "black-neck-acanthosis-nigricans-treatment",
            "sun-damage-treatment",
        ),
        "featured_links": (
            ("/treatments/pigmentation-treatment/", "Pigmentation & Dark Spots Treatment"),
            ("/treatments/melasma-treatment/", "Melasma (Jhaiya) Treatment"),
            ("/treatments/q-switched-laser-toning/", "Q-Switched Laser Toning"),
            ("/treatments/chemical-peels/", "Dermatologist Chemical Peels"),
            ("/treatments/dark-circles-under-eye-treatment/", "Dark Circles & Under-Eye Care"),
            ("/blog/post-acne-dark-marks/", "Post-Acne Dark Marks Guide"),
        ),
    },
    {
        "key": "laser-care",
        "label": "Laser hair reduction & light procedures",
        "hub_url": "/treatments/?concern=laser",
        "hub_label": "Explore all laser care guides",
        "slugs": (
            "laser-hair-reduction",
            "white-hair-removal",
            "laser-tattoo-removal",
            "ipl-photofacial",
        ),
        "featured_links": (
            ("/treatments/laser-hair-reduction/", "Laser Hair Removal & Reduction"),
            ("/treatments/white-hair-removal/", "White & Grey Facial Hair Removal"),
            ("/treatments/laser-tattoo-removal/", "Q-Switched Laser Tattoo Removal"),
            ("/treatments/ipl-photofacial/", "IPL Photofacial for Redness & Spots"),
            ("/treatments/q-switched-laser-toning/", "Q-Switched Laser Toning"),
        ),
    },
    {
        "key": "aesthetic-tightening",
        "label": "Aesthetic dermatology & skin quality",
        "hub_url": "/treatments/?concern=aesthetic",
        "hub_label": "Explore all aesthetic care guides",
        "slugs": (
            "hydrafacial-medifacial",
            "botulinum-toxin-dermal-fillers",
            "hifu-treatment",
            "rf-skin-tightening",
            "hifu-rf-skin-tightening",
            "cryolipolysis-body-contouring",
        ),
        "featured_links": (
            ("/treatments/hydrafacial-medifacial/", "Hydrafacial & Medifacial in Jammu"),
            ("/treatments/hifu-rf-skin-tightening/", "Compare HIFU vs RF Skin Tightening"),
            ("/treatments/hifu-treatment/", "HIFU Non-Surgical Skin Lifting"),
            ("/treatments/rf-skin-tightening/", "RF Skin Tightening"),
            ("/treatments/botulinum-toxin-dermal-fillers/", "Botulinum Toxin & Dermal Fillers"),
        ),
    },
    {
        "key": "medical-dermatology",
        "label": "Medical, paediatric & surgical dermatology",
        "hub_url": "/treatments/?concern=medical",
        "hub_label": "Explore all medical dermatology guides",
        "slugs": (
            "eczema-atopic-dermatitis-treatment",
            "fungal-infection-treatment",
            "vitiligo-treatment",
            "psoriasis-treatment",
            "paediatric-dermatology",
            "urticaria-hives-treatment",
            "skin-allergy-treatment",
            "contact-dermatitis-treatment",
            "rosacea-treatment",
            "scabies-treatment",
            "lichen-planus-treatment",
            "molluscum-contagiosum-treatment",
            "wart-mole-skin-tag-removal",
            "dpn-seborrheic-keratosis-removal",
            "cyst-lipoma-removal",
            "corn-removal-treatment",
            "ingrown-toenail-nail-surgery",
            "xanthelasma-removal",
            "skin-abscess-incision-drainage",
            "skin-biopsy",
            "skin-cancer-screening",
            "sti-std-treatment",
        ),
        "featured_links": (
            ("/treatments/fungal-infection-treatment/", "Fungal Infection & Ringworm Care"),
            ("/treatments/eczema-atopic-dermatitis-treatment/", "Eczema & Atopic Dermatitis"),
            ("/treatments/paediatric-dermatology/", "Child Skin Specialist (Paediatric)"),
            ("/treatments/vitiligo-treatment/", "Vitiligo Diagnosis & Care"),
            ("/treatments/psoriasis-treatment/", "Psoriasis Care (Skin, Scalp & Nails)"),
            ("/treatments/wart-mole-skin-tag-removal/", "Wart, Mole & Skin Tag Removal"),
        ),
    },
)

BRANCH_PRIORITY_TREATMENTS: tuple[tuple[str, str], ...] = (
    ("/treatments/acne-treatment/", "Acne & Pimple Treatment"),
    ("/treatments/acne-scar-treatment/", "Acne Scar Treatment & MNRF"),
    ("/treatments/laser-hair-reduction/", "Laser Hair Removal & Reduction"),
    ("/treatments/hydrafacial-medifacial/", "Hydrafacial & Medifacial"),
    ("/treatments/hair-fall-treatment/", "Hair Fall, PRP & GFC Treatment"),
    ("/treatments/hair-transplant/", "Hair Transplant Assessment"),
    ("/treatments/pigmentation-treatment/", "Pigmentation & Melasma Care"),
    ("/treatments/paediatric-dermatology/", "Paediatric Dermatology"),
)


def cluster_for_page(page) -> dict[str, object] | None:
    """Return curated topic-cluster peer links (excluding the current page itself)."""
    if page is None:
        return None
    slug = getattr(page, "slug", "") or ""
    try:
        current_url = page.url or ""
    except Exception:
        current_url = ""
    for cluster in CLUSTERS:
        if slug in cluster["slugs"]:
            peers = [
                {"url": u, "label": lbl}
                for u, lbl in cluster["featured_links"]
                if u != current_url and not u.endswith(f"/{slug}/")
            ][:5]
            return {
                "key": cluster["key"],
                "label": cluster["label"],
                "hub_url": cluster["hub_url"],
                "hub_label": cluster["hub_label"],
                "peers": peers,
            }
    return None
