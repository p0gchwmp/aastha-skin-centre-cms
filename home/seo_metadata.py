"""Centralized, CMS-respecting SEO title & meta description resolver (Phase 10.3C).

Design rules:
1. Never mutate Wagtail revisions or override custom editor-authored metadata.
2. Known legacy/seed titles and descriptions are upgraded to evidence-backed,
   GSC-aligned metadata with verified clinic facts only.
3. Never append the brand name twice (`| Aastha Skin | Aastha Skin Centre`).
4. Keep titles crisp for mobile SERPs (92.7% of Aastha impressions are mobile).
"""

from __future__ import annotations

import re

# Verified clinical credential string aligned with owner clinic truth constraints.
VERIFIED_DOCTOR_QUAL = "MD Dermatology, Venereology & Leprology"

# Known legacy/seed titles mapped by normalized path -> upgraded SEO title (brand-complete).
# Only applied when the stored Wagtail seo_title is empty OR matches a known legacy seed;
# any custom title saved by an editor in Wagtail is preserved verbatim (with double-brand dedupe).
LEGACY_TITLE_UPGRADES: dict[str, dict[str, object]] = {
    "/": {
        "legacy": {
            "Dermatologist in Jammu",
            "Dermatologist in Jammu | Aastha Skin Centre",
            "Home",
            "Aastha Skin & Dermato-Cosmetic Centre",
        },
        "title": "Skin Clinic & Dermatologist in Jammu | Aastha Skin Centre",
    },
    "/dr-cheena-langer/": {
        "legacy": {
            "Dr. Cheena Langer, Dermatologist in Jammu",
            "Dr. Cheena Langer",
            "Dr. Cheena Langer — Dermatologist in Jammu",
        },
        "title": "Dr. Cheena Langer — Dermatologist in Jammu | Aastha",
    },
    "/locations/": {
        "legacy": {
            "Aastha Skin Centre Locations in Jammu",
            "Locations",
            "Clinic Locations",
        },
        "title": "Skin Clinic Locations in Jammu: Karan Nagar & Paloura | Aastha",
    },
    "/locations/karan-nagar/": {
        "legacy": {
            "Dermatologist & Skin Clinic in Karan Nagar, Jammu",
            "Karan Nagar",
            "Karan Nagar / Amphalla",
        },
        "title": "Dermatology Clinic in Karan Nagar, Jammu | Aastha",
    },
    "/locations/paloura/": {
        "legacy": {
            "Dermatologist & Skin Clinic in Paloura Chowk, Jammu",
            "Paloura",
            "Paloura Chowk",
        },
        "title": "Skin Clinic in Paloura, Jammu | Aastha",
    },
    "/book-appointment/": {
        "legacy": {
            "Book Dermatologist Appointment in Jammu | Aastha Skin",
            "Book Appointment",
            "Request a Consultation",
        },
        "title": "Book Dermatologist Appointment in Jammu | Aastha",
    },
    "/contact/": {
        "legacy": {
            "Contact Aastha Skin Centre Jammu | Call & WhatsApp",
            "Contact",
            "Contact Us",
        },
        "title": "Contact Aastha Skin Centre, Jammu | Call & WhatsApp",
    },
    "/about/": {
        "legacy": {
            "About Aastha Skin Centre Jammu | Dr Cheena Langer",
            "About",
            "About Us",
        },
        "title": "About Aastha Skin Centre, Jammu | Dr. Cheena Langer",
    },
    "/blog/": {
        "legacy": {
            "Dermatology Blog in Jammu | Aastha Skin",
            "The Skin Journal",
            "Blog",
        },
        "title": "Skin Journal & Dermatology Guides, Jammu | Aastha",
    },
    "/treatments/": {
        "legacy": {
            "Skin & Hair Treatments in Jammu",
            "Treatments",
            "Dermatology Treatments in Jammu",
        },
        "title": "Dermatology, Skin & Laser Treatments in Jammu | Aastha",
    },
    "/conditions/": {
        "legacy": {
            "Skin & Hair Concerns in Jammu",
            "Conditions",
            "Patient Concerns",
        },
        "title": "Skin & Hair Conditions Treated in Jammu | Aastha",
    },
    "/treatments/laser-hair-reduction/": {
        "legacy": {
            "Laser Hair Reduction in Jammu",
            "Laser Hair Reduction",
        },
        "title": "Laser Hair Removal & Reduction in Jammu | Aastha",
    },
    "/treatments/acne-scar-treatment/": {
        "legacy": {
            "Acne Scar Treatment in Jammu",
            "Acne Scar Treatment",
        },
        "title": "Acne Scar Treatment in Jammu | Aastha Skin Centre",
    },
    "/treatments/hydrafacial-medifacial/": {
        "legacy": {
            "Hydrafacial & Medifacial Treatment in Jammu",
            "Hydrafacial & Medifacial",
        },
        "title": "Hydrafacial & Medifacial in Jammu | Aastha Skin Centre",
    },
    "/treatments/mnrf-treatment/": {
        "legacy": {
            "MNRF Treatment in Jammu",
            "MNRF Treatment",
        },
        "title": "MNRF Treatment in Jammu for Scars & Pores | Aastha",
    },
    "/treatments/prp-gfc-hair-treatment/": {
        "legacy": {
            "PRP & GFC Hair Treatment in Jammu",
            "PRP & GFC Hair Treatment",
        },
        "title": "PRP & GFC Hair Treatment in Jammu | Aastha Skin Centre",
    },
    "/treatments/hair-transplant/": {
        "legacy": {
            "Hair Transplant in Jammu",
            "Hair Transplant",
        },
        "title": "Hair Transplant in Jammu | Dr. Cheena Langer | Aastha",
    },
    "/treatments/hair-fall-treatment/": {
        "legacy": {
            "Hair Fall Treatment in Jammu",
            "Hair Fall Treatment",
        },
        "title": "Hair Fall Treatment in Jammu | Aastha Skin Centre",
    },
    "/treatments/laser-tattoo-removal/": {
        "legacy": {
            "Laser Tattoo Removal in Jammu",
            "Laser Tattoo Removal",
        },
        "title": "Laser Tattoo Removal in Jammu | Aastha Skin Centre",
    },
    "/treatments/paediatric-dermatology/": {
        "legacy": {
            "Paediatric Dermatology in Jammu",
            "Paediatric Dermatology",
        },
        "title": "Child Skin Specialist & Paediatric Dermatology, Jammu | Aastha",
    },
    "/treatments/fungal-infection-treatment/": {
        "legacy": {
            "Fungal Infection Treatment in Jammu",
            "Fungal Infection Treatment",
        },
        "title": "Fungal Infection & Ringworm Treatment in Jammu | Aastha",
    },
    "/treatments/seborrheic-dermatitis-dandruff/": {
        "legacy": {
            "Seborrheic Dermatitis & Dandruff Treatment in Jammu",
            "Seborrheic Dermatitis & Dandruff",
        },
        "title": "Dandruff & Seborrheic Dermatitis Treatment, Jammu | Aastha",
    },
}

LEGACY_DESCRIPTION_UPGRADES: dict[str, dict[str, object]] = {
    "/": {
        "legacy_prefixes": (
            "Consult Dr. Cheena Langer for skin, hair, laser and aesthetic care in Jammu.",
        ),
        "description": (
            "Consult Dr. Cheena Langer, MD Dermatology, Venereology & Leprology, at Aastha Skin Centre "
            "in Karan Nagar or Paloura, Jammu. View timings and request a consultation."
        ),
    },
    "/dr-cheena-langer/": {
        "legacy_prefixes": (
            "Meet Dr. Cheena Langer, dermatologist in Jammu, for skin, hair, laser and aesthetic care.",
        ),
        "description": (
            "Dr. Cheena Langer is a female MD Dermatologist, laser & hair-transplant specialist in Jammu "
            "at Karan Nagar (11 AM–3 PM) and Paloura (6–8 PM). Confirm same-day slots."
        ),
    },
    "/locations/karan-nagar/": {
        "legacy_prefixes": (
            "Consult Dr. Cheena Langer at Aastha Skin Centre, Karan Nagar, Jammu,",
        ),
        "description": (
            "Visit Aastha Skin Centre, Lane 2, Karan Nagar near Amphalla Chowk, Jammu. "
            "Clinic hours 10 AM–8 PM; Dr. Cheena Langer 11 AM–3 PM (confirm same-day availability)."
        ),
    },
    "/locations/paloura/": {
        "legacy_prefixes": (
            "Consult Dr. Cheena Langer in Paloura, Jammu, for skin, hair, laser",
        ),
        "description": (
            "Visit Aastha Skin Centre at Paloura Chowk, Jammu (convenient for Rupnagar, Janipur & Muthi). "
            "Dr. Cheena Langer consults 6–8 PM; confirm same-day slots with reception."
        ),
    },
    "/locations/": {
        "legacy_prefixes": (
            "Find Aastha Skin Centre clinics in Jammu at Karan Nagar and Paloura Chowk,",
        ),
        "description": (
            "Compare Aastha Skin Centre's two Jammu clinics—Karan Nagar / Amphalla and Paloura Chowk—"
            "with verified addresses, consultation timings, Maps links and J&K travel guidance."
        ),
    },
    "/treatments/laser-hair-reduction/": {
        "legacy_prefixes": (
            "Explore laser hair reduction in Jammu with Dr. Cheena Langer",
        ),
        "description": (
            "Dermatologist-supervised laser hair removal & reduction in Jammu with Dr. Cheena Langer "
            "at Karan Nagar & Paloura. Learn suitability, session planning and safety."
        ),
    },
    "/treatments/mnrf-treatment/": {
        "legacy_prefixes": (
            "Explore MNRF",
            "Learn about MNRF",
        ),
        "description": (
            "Dermatologist-led MNRF (microneedling radiofrequency) treatment in Jammu for acne scars, "
            "enlarged pores and texture at Aastha Skin Centre. Book an assessment."
        ),
    },
    "/treatments/hydrafacial-medifacial/": {
        "legacy_prefixes": (
            "Explore dermatologist-led Hydrafacial and medifacial treatment",
        ),
        "description": (
            "Dermatologist-guided Hydrafacial & medifacial in Jammu for dullness, congestion and hydration "
            "at Karan Nagar & Paloura. Consultation-led suitability & transparent planning."
        ),
    },
    "/treatments/acne-scar-treatment/": {
        "legacy_prefixes": (
            "Explore personalised acne scar treatment in Jammu with Dr. Cheena Langer.",
        ),
        "description": (
            "Acne scar treatment in Jammu with Dr. Cheena Langer (MD Dermatology): MNRF, fractional CO2, "
            "subcision & peels matched to your scar type at Karan Nagar or Paloura."
        ),
    },
    "/treatments/hair-transplant/": {
        "legacy_prefixes": (
            "Explore hair transplant",
            "Learn about hair transplant",
            "Consult Dr. Cheena Langer for hair transplant",
        ),
        "description": (
            "Dermatologist-led hair transplant assessment and surgical planning in Jammu with "
            "Dr. Cheena Langer at Aastha Skin Centre. Review candidacy, stages and aftercare."
        ),
    },
    "/book-appointment/": {
        "legacy_prefixes": (
            "Book an appointment",
            "Request a dermatology",
        ),
        "description": (
            "Request a consultation with Dr. Cheena Langer at Aastha Skin Centre, Karan Nagar or Paloura, "
            "Jammu. ₹500 consultation with 10-day same-concern follow-up; reception confirms slots."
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

    # Strip redundant trailing brand suffixes like "| Aastha Skin Jammu" or "| Aastha Skin"
    stripped = _TRAILING_BRAND_RE.sub("", cleaned).strip()
    brand_full = (short_name or "Aastha Skin Centre").strip()

    # If the core title itself already contains "Aastha" (e.g., "About Aastha Skin Centre, Jammu"),
    # do NOT append a second brand suffix.
    if re.search(r"\baastha\b", stripped, re.IGNORECASE):
        return stripped

    candidate_full = f"{stripped} | {brand_full}"
    if len(candidate_full) <= 65:
        return candidate_full

    candidate_short = f"{stripped} | Aastha"
    if len(candidate_short) <= 65:
        return candidate_short

    # Trim overly verbose base titles cleanly at word boundary if still > 65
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

    spec = LEGACY_TITLE_UPGRADES.get(path)
    if spec:
        legacy_set = {item.casefold() for item in spec["legacy"]}
        # Also match stripped version (without legacy "| Aastha Skin ..." suffix)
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
            return "Search 52 dermatologist-reviewed skin, hair and laser treatment guides, Skin Journal articles and Jammu clinic information at Aastha Skin Centre."
        return default_desc

    path = _norm_path(page, request)
    raw_desc = (getattr(page, "search_description", "") or "").strip()
    spec = LEGACY_DESCRIPTION_UPGRADES.get(path)
    if spec:
        prefixes = tuple(spec.get("legacy_prefixes", ()))
        if not raw_desc or any(raw_desc.startswith(prefix) for prefix in prefixes):
            return str(spec["description"])

    return raw_desc or (getattr(page, "introduction", "") or "").strip() or default_desc
