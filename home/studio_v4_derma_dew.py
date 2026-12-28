"""Private-review deterministic Wagtail CMS index for the sitewide Derma Dew guide.

Strictly gated behind STUDIO_V4_DERMA_DEW (independent of public release).
Zero external AI calls, zero user-data storage, strictly read-only published Wagtail content.
"""
import re
from html import unescape

from django.conf import settings
from django.http import Http404, JsonResponse
from django.utils.text import slugify
from wagtail.models import Site

from home.complete_preview import studio_v4_enabled, studio_v4_release_enabled
from home.models import BlogPage, ClinicPage, DoctorPage, SiteSettings, TreatmentPage
from home.templatetags.editorial_studio_v4 import v4_doctor_work


def _short_title(title):
    text = str(title or "").strip()
    for suffix in (" in Jammu", " Treatment in Jammu", " in Jammu, J&K"):
        if text.endswith(suffix):
            text = text[: -len(suffix)]
    return text.strip() or str(title or "")


def _guide_group(slug):
    s = str(slug or "").lower()
    if any(k in s for k in ("acne", "scar", "keloid", "mnrf", "peel")):
        return "acne"
    if any(k in s for k in ("melasma", "pigment", "freckle", "sun-damage", "dark-circle", "dark-lip", "black-neck", "vitiligo")):
        return "pigment"
    if any(k in s for k in ("hair", "alopecia", "dandruff", "prp", "scalp")):
        return "hair"
    if any(k in s for k in ("laser", "ipl", "co2", "q-switched", "tattoo")):
        return "laser"
    if any(k in s for k in ("botulinum", "hifu", "rf-", "hydrafacial", "cryolipolysis")):
        return "aesthetic"
    return "medical"


def derma_dew_enabled(request):
    if not request:
        return False
    if studio_v4_release_enabled():
        return bool(getattr(settings, "STUDIO_V4_DERMA_DEW", False))
    return bool(
        getattr(settings, "STUDIO_V4_CREATIVE_REVIEW", False)
        and studio_v4_enabled(request)
        and getattr(settings, "STUDIO_V4_DERMA_DEW", False)
    )


def _strip_tags(text):
    clean = re.sub(r"<[^>]+>", " ", str(text or ""))
    return re.sub(r"\s+", " ", unescape(clean)).strip()


def _extract_chapters(page):
    chapters = []
    seen = set()
    body = getattr(page, "body", None)
    if not body:
        return chapters
    try:
        for block in body:
            btype = getattr(block, "block_type", "")
            val = getattr(block, "value", None)
            if btype in {"heading", "section_heading"} and val:
                title = _strip_tags(val)
                if title and title not in seen:
                    seen.add(title)
                    chapters.append({"title": title, "anchor": slugify(title)})
            elif btype in {"rich_text", "paragraph"} and val:
                for match in re.findall(r"<h2[^>]*>(.*?)</h2>", str(val), flags=re.I | re.S):
                    title = _strip_tags(match)
                    if title and title not in seen:
                        seen.add(title)
                        chapters.append({"title": title, "anchor": slugify(title)})
            elif btype == "faq" and val:
                title = "Frequently asked questions"
                if title not in seen:
                    seen.add(title)
                    chapters.append({"title": title, "anchor": slugify(title)})
    except Exception:
        pass
    return chapters[:8]


CONCERN_GROUPS = [
    {
        "slug": "acne-pimples-and-scars",
        "title": "Acne, pimples and scars",
        "url": "/conditions/#acne-pimples-and-scars",
        "summary": "Teenage, adult and hormonal acne, blackheads, acne marks and acne scars.",
        "keywords": "acne pimples zits breakouts blackheads whiteheads acne marks acne scars oily skin cystic",
    },
    {
        "slug": "pigmentation-and-colour-changes",
        "title": "Pigmentation and colour changes",
        "url": "/conditions/#pigmentation-and-colour-changes",
        "summary": "Melasma, uneven tone, dark lips, under-eye dark circles, black neck, freckles and vitiligo.",
        "keywords": "pigmentation melasma jhaiya dark spots dark circles dark lips black neck freckles sun spots vitiligo white patches tanning",
    },
    {
        "slug": "itching-allergy-and-inflammatory-rashes",
        "title": "Itching, allergy and inflammatory rashes",
        "url": "/conditions/#itching-allergy-and-inflammatory-rashes",
        "summary": "Eczema, atopic dermatitis, contact dermatitis, skin allergy, hives, psoriasis, rosacea and lichen planus.",
        "keywords": "itching khujli rash allergy eczema dry skin hives urticaria psoriasis rosacea redness lichen planus",
    },
    {
        "slug": "fungal-and-other-skin-infections",
        "title": "Fungal and other skin infections",
        "url": "/conditions/#fungal-and-other-skin-infections",
        "summary": "Ringworm, jock itch, athlete's foot, scabies, molluscum, skin abscess and confidential STI/STD care.",
        "keywords": "fungal infection ringworm dad daad tinea jock itch athletes foot scabies molluscum abscess boil sti std infection",
    },
    {
        "slug": "hair-scalp-and-unwanted-hair",
        "title": "Hair, scalp and unwanted hair",
        "url": "/conditions/#hair-scalp-and-unwanted-hair",
        "summary": "Hair fall, thinning, alopecia areata, dandruff, PRP/GFC, hair transplant, laser hair reduction and white/grey hair removal.",
        "keywords": "hair fall hair loss thinning balding alopecia dandruff itchy scalp prp gfc hair transplant laser hair removal unwanted hair white grey hair",
    },
    {
        "slug": "moles-growths-nails-and-minor-procedures",
        "title": "Moles, growths, nails and minor procedures",
        "url": "/conditions/#moles-growths-nails-and-minor-procedures",
        "summary": "Warts, moles, skin tags, DPN, cysts, lipomas, xanthelasma, ingrown toenail, corns and skin biopsy.",
        "keywords": "wart mole skin tag growth lump cyst lipoma xanthelasma ingrown toenail nail corn biopsy skin cancer",
    },
    {
        "slug": "scars-texture-and-skin-quality",
        "title": "Scars, texture and skin quality",
        "url": "/conditions/#scars-texture-and-skin-quality",
        "summary": "Acne scars, chickenpox scars, keloids, MNRF, fractional CO2 laser and chemical peels.",
        "keywords": "scars pits chickenpox keloid raised scar texture pores resurfacing mnrf co2 laser chemical peel",
    },
    {
        "slug": "childrens-dermatology",
        "title": "Children's dermatology",
        "url": "/conditions/#childrens-dermatology",
        "summary": "Age-appropriate skin, hair and scalp care for infants, children and families.",
        "keywords": "child children kid baby infant paediatric pediatric childhood eczema molluscum scabies family",
    },
]


def build_derma_dew_payload(request):
    site = Site.find_for_request(request)
    site_settings = SiteSettings.for_site(site) if site else None

    treatments = []
    for page in TreatmentPage.objects.live().public().order_by("title"):
        treatments.append({
            "title": page.title,
            "shortTitle": _short_title(page.title),
            "slug": page.slug,
            "url": page.get_url(request=request) or f"/treatments/{page.slug}/",
            "group": _guide_group(page.slug),
            "summary": _strip_tags(getattr(page, "introduction", ""))[:220],
            "chapters": _extract_chapters(page),
        })

    journal = []
    for post in BlogPage.objects.live().public().order_by("title"):
        journal.append({
            "title": post.title,
            "slug": post.slug,
            "url": post.get_url(request=request) or f"/blog/{post.slug}/",
            "summary": _strip_tags(getattr(post, "introduction", ""))[:220],
        })

    clinics = []
    for page in ClinicPage.objects.live().public().select_related("clinic").order_by("slug"):
        rec = getattr(page, "clinic", None)
        doctor_slot = (
            "11:00 AM–3:00 PM (confirm same-day availability)"
            if page.slug == "karan-nagar"
            else "6:00 PM–8:00 PM (confirm same-day availability)"
        )
        clinics.append({
            "name": getattr(rec, "name", None) or page.title,
            "slug": page.slug,
            "url": page.get_url(request=request) or f"/locations/{page.slug}/",
            "address": _strip_tags(getattr(rec, "address", "")),
            "mapsUrl": getattr(rec, "google_maps_url", "") or "",
            "clinicHours": "10:00 AM–8:00 PM",
            "doctorHours": doctor_slot,
            "landline": getattr(rec, "landline", "") or "",
        })

    doctor_page = DoctorPage.objects.live().public().select_related("doctor").first()
    doc_rec = getattr(doctor_page, "doctor", None) if doctor_page else None
    doctor = {
        "name": getattr(doc_rec, "name", None) or "Dr. Cheena Langer",
        "qualifications": "MD Dermatology, Venereology & Leprology",
        "specialty": "Dermatologist, laser and hair-transplant specialist.",
        "url": doctor_page.get_url(request=request) if doctor_page else "/dr-cheena-langer/",
        "shortBio": _strip_tags(getattr(doc_rec, "short_bio", ""))[:240] if doc_rec else "",
        "publications": v4_doctor_work(doctor_page) if doctor_page else [],
    }

    primary_mobile = getattr(site_settings, "primary_mobile", "") if site_settings else "70066 13362"
    secondary_mobile = getattr(site_settings, "secondary_mobile", "") if site_settings else "97966 76541"
    primary_digits = getattr(site_settings, "primary_phone_digits", "") if site_settings else "7006613362"
    whatsapp_url = getattr(site_settings, "whatsapp_url", "") if site_settings else "https://wa.me/917006613362"

    return {
        "brand": "Aastha Skin & Dermato-Cosmetic Centre",
        "policy": {
            "fee": "₹500 dermatologist consultation at either Jammu branch.",
            "followUp": "One follow-up consultation for the same concern is included within 10 days.",
            "confirmation": "A website or WhatsApp request is not an automatically confirmed appointment — reception confirms your branch, date and doctor availability.",
            "preparation": "Bring previous prescriptions, skincare product names and any relevant reports.",
        },
        "reception": {
            "primaryMobile": primary_mobile or "70066 13362",
            "secondaryMobile": secondary_mobile or "97966 76541",
            "telHref": f"tel:+91{primary_digits or '7006613362'}",
            "whatsappUrl": whatsapp_url or "https://wa.me/917006613362",
            "bookingUrl": "/book-appointment/",
            "contactUrl": "/contact/",
        },
        "doctor": doctor,
        "clinics": clinics,
        "concerns": CONCERN_GROUPS,
        "treatments": treatments,
        "journal": journal,
    }


def serve_derma_dew_index(request):
    if not derma_dew_enabled(request):
        raise Http404

    payload = build_derma_dew_payload(request)
    response = JsonResponse(payload)
    response["Cache-Control"] = "private, max-age=300"
    response["X-Robots-Tag"] = "noindex, nofollow"
    return response
