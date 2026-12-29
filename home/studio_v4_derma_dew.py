"""Private-review deterministic Wagtail CMS index for the sitewide Derma Dew guide.

Strictly gated behind STUDIO_V4_DERMA_DEW (independent of public release).
Zero external AI calls, zero user-data storage, strictly read-only published Wagtail content.
"""
import re
from html import unescape

from django.conf import settings
from django.http import Http404, JsonResponse
from django.utils import timezone
from django.utils.text import slugify
from wagtail.models import Site

from home.complete_preview import studio_v4_enabled, studio_v4_release_enabled
from home.models import (
    BlogPage,
    ClinicFAQ,
    ClinicPage,
    DermaDewKnowledgeEntry,
    DoctorPage,
    SiteSettings,
    TreatmentPage,
)
from home.studio_v4_education_library import merge_wagtail_and_education_library
from home.studio_v4_jammu_knowledge import get_live_localities, get_live_regional_terms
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


def _parse_time_window_minutes(text, fallback_start, fallback_end):
    """Extracts the first 'HH:MM AM–HH:MM PM' range from Wagtail hours text into minute offsets."""
    m = re.search(
        r"(\d{1,2})(?::(\d{2}))?\s*(am|pm)\s*[–—\-to]+\s*(\d{1,2})(?::(\d{2}))?\s*(am|pm)",
        str(text or ""),
        flags=re.I,
    )
    if not m:
        return fallback_start, fallback_end

    def to_mins(h_str, m_str, ap):
        h = int(h_str)
        mn = int(m_str or 0)
        is_pm = ap.lower() == "pm"
        if is_pm and h != 12:
            h += 12
        elif not is_pm and h == 12:
            h = 0
        return h * 60 + mn

    return to_mins(m.group(1), m.group(2), m.group(3)), to_mins(m.group(4), m.group(5), m.group(6))


def _format_digits_spaced(raw):
    d = re.sub(r"\D", "", str(raw or ""))[-10:]
    if len(d) == 10:
        return f"{d[:5]} {d[5:]}"
    return str(raw or "").strip()


def _normalise_cms_hours(raw_text, fallback_hours, *, is_doctor=False, slug=""):
    """Reads live Wagtail hours while preventing unverified daily/Sunday availability assertions."""
    cleaned = _strip_tags(raw_text)
    if not cleaned:
        return fallback_hours
    # Legacy fixture strings asserted specific Mon–Sat / Sun availability and 4:00 PM at Karan Nagar.
    # Honour verified clinic truth when legacy day-of-week fixture strings are present,
    # while passing any newly edited admin hours straight through!
    if re.search(r"\bMon[–—\-]Sat\b.*\bSun\b", cleaned, flags=re.I):
        if is_doctor:
            if slug == "karan-nagar" and "11:00 AM–4:00 PM" in cleaned:
                return "11:00 AM–3:00 PM (confirm same-day availability)"
            primary = re.split(r"\bSun\b", cleaned, maxsplit=1, flags=re.I)[0]
            primary = re.sub(r"\bMon[–—\-]Sat\s*", "", primary, flags=re.I).strip()
            return f"{primary} (confirm same-day availability)" if primary else fallback_hours
        return "10:00 AM–8:00 PM"
    if is_doctor and "confirm" not in cleaned.lower():
        return f"{cleaned} (confirm same-day availability)"
    return cleaned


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
        default_doc_hours = (
            "11:00 AM–3:00 PM (confirm same-day availability)"
            if page.slug == "karan-nagar"
            else "6:00 PM–8:00 PM (confirm same-day availability)"
        )
        raw_clinic_hours = _normalise_cms_hours(
            getattr(rec, "reception_hours", ""),
            "10:00 AM–8:00 PM",
            is_doctor=False,
            slug=page.slug,
        )
        raw_doctor_hours = _normalise_cms_hours(
            getattr(rec, "doctor_hours", ""),
            default_doc_hours,
            is_doctor=True,
            slug=page.slug,
        )
        c_open, c_close = _parse_time_window_minutes(raw_clinic_hours, 10 * 60, 20 * 60)
        d_start, d_end = _parse_time_window_minutes(
            raw_doctor_hours,
            11 * 60 if page.slug == "karan-nagar" else 18 * 60,
            15 * 60 if page.slug == "karan-nagar" else 20 * 60,
        )
        clinics.append({
            "name": getattr(rec, "name", None) or page.title,
            "slug": page.slug,
            "url": page.get_url(request=request) or f"/locations/{page.slug}/",
            "address": _strip_tags(getattr(rec, "address", "")),
            "mapsUrl": getattr(rec, "google_maps_url", "") or "",
            "clinicHours": raw_clinic_hours,
            "doctorHours": raw_doctor_hours,
            "schedule": {
                "clinicOpenMin": c_open,
                "clinicCloseMin": c_close,
                "doctorStartMin": d_start,
                "doctorEndMin": d_end,
            },
            "landline": getattr(rec, "landline", "") or "",
        })

    doctors = []
    for dp in DoctorPage.objects.live().public().select_related("doctor").order_by("path"):
        doc_rec = getattr(dp, "doctor", None)
        doctors.append({
            "name": getattr(doc_rec, "name", None) or dp.title,
            "qualifications": getattr(doc_rec, "qualifications", None) or "MD Dermatology, Venereology & Leprology",
            "specialty": getattr(doc_rec, "role", None) or "Dermatologist, laser and hair-transplant specialist.",
            "url": dp.get_url(request=request) or "/dr-cheena-langer/",
            "shortBio": _strip_tags(getattr(doc_rec, "short_bio", ""))[:240] if doc_rec else "",
            "publications": v4_doctor_work(dp),
        })
    doctor = doctors[0] if doctors else {
        "name": "Dr. Cheena Langer",
        "qualifications": "MD Dermatology, Venereology & Leprology",
        "specialty": "Dermatologist, laser and hair-transplant specialist.",
        "url": "/dr-cheena-langer/",
        "shortBio": "",
        "publications": [],
    }

    currency = getattr(site_settings, "currency_symbol", "₹") if site_settings else "₹"
    fee_val = getattr(site_settings, "consultation_fee", None) if site_settings else None
    fee_amount = int(fee_val) if fee_val is not None else 500
    fee_display = f"{currency}{fee_amount}"
    follow_up_days = int(getattr(site_settings, "follow_up_days", 10) or 10) if site_settings else 10
    follow_up_included = bool(getattr(site_settings, "follow_up_included", True)) if site_settings else True
    fee_note_raw = (
        getattr(site_settings, "fee_note", "").strip()
        if site_settings and getattr(site_settings, "fee_note", "").strip()
        else f"One follow-up consultation for the same concern is included within {follow_up_days} days."
    )
    fee_note = re.sub(
        r"\bwithin\s+the\s+stated\s+period\b",
        f"within {follow_up_days} days",
        fee_note_raw,
        flags=re.I,
    )
    if follow_up_included and str(follow_up_days) not in fee_note:
        fee_note = f"{fee_note.rstrip('.')} (follow-up window: {follow_up_days} days)."
    confirmation_text = (
        getattr(site_settings, "appointment_confirmation_text", "").strip()
        if site_settings and getattr(site_settings, "appointment_confirmation_text", "").strip()
        else "A website or WhatsApp request is not an automatically confirmed appointment — reception confirms your branch, date and doctor availability."
    )

    primary_raw = getattr(site_settings, "primary_mobile", "") if site_settings else "7006613362"
    secondary_raw = getattr(site_settings, "secondary_mobile", "") if site_settings else "9796676541"
    whatsapp_raw = getattr(site_settings, "whatsapp_mobile", "") if site_settings else primary_raw
    primary_digits = re.sub(r"\D", "", primary_raw or "7006613362")[-10:]
    whatsapp_digits = re.sub(r"\D", "", whatsapp_raw or primary_digits)[-10:]

    allow_unreviewed_education = bool(getattr(settings, "AASTHA_ALLOW_UNREVIEWED_EDUCATION", False))
    knowledge_entries = []
    withdrawn_slugs = set()
    try:
        # Track entries explicitly deactivated or archived by Dr. Cheena Langer so they are withdrawn
        withdrawn_slugs = set(
            DermaDewKnowledgeEntry.objects.filter(is_active=False).values_list("slug", flat=True)
        ) | set(
            DermaDewKnowledgeEntry.objects.filter(review_status="archived").values_list("slug", flat=True)
        )
        # Strict clinician governance: only live, active, explicitly APPROVED entries are publicly authoritative
        for entry in (
            DermaDewKnowledgeEntry.objects.filter(
                live=True,
                is_active=True,
                review_status="approved",
            )
            .select_related("linked_page", "reviewed_by")
            .order_by("sort_order", "title")
        ):
            linked_url = ""
            if entry.linked_page and entry.linked_page.live:
                linked_url = entry.linked_page.get_url(request=request) or ""
            knowledge_entries.append({
                "title": entry.title,
                "slug": entry.slug,
                "category": entry.category,
                "synonyms": entry.synonym_list(),
                "answer": _strip_tags(entry.approved_answer),
                "citation": entry.source_citation or (entry.linked_page.title if entry.linked_page else "Aastha Skin Centre CMS"),
                "url": linked_url,
                "reviewStatus": entry.review_status,
                "isPubliclyAuthoritative": True,
                "reviewedBy": entry.reviewed_by.name if entry.reviewed_by else "",
                "sourceType": "authoritative_cms_fact",
            })
    except Exception:
        knowledge_entries = []
    knowledge_entries = merge_wagtail_and_education_library(
        knowledge_entries,
        withdrawn_slugs=withdrawn_slugs,
        include_unreviewed_baseline=allow_unreviewed_education,
    )

    faqs = []
    try:
        for faq in (
            ClinicFAQ.objects.filter(live=True, is_active=True)
            .select_related("linked_page")
            .order_by("sort_order", "question")
        ):
            linked_url = ""
            if faq.linked_page and faq.linked_page.live:
                linked_url = faq.linked_page.get_url(request=request) or ""
            faqs.append({
                "question": faq.question,
                "answer": _strip_tags(faq.answer),
                "category": faq.category,
                "url": linked_url,
                "sourceType": "authoritative_cms_fact",
            })
    except Exception:
        faqs = []

    localities = get_live_localities()
    regional_terms = get_live_regional_terms(request=request)

    return {
        "brand": getattr(site_settings, "clinic_name", None) or "Aastha Skin & Dermato-Cosmetic Centre",
        "source": "wagtail-live-cms",
        "knowledgeMeta": {
            "generatedAt": timezone.now().isoformat(),
            "authoritativeSource": "Wagtail CMS (Published Records Only)",
            "liveTreatments": len(treatments),
            "liveClinics": len(clinics),
            "liveDoctors": len(doctors),
            "liveKnowledgeEntries": len(knowledge_entries),
            "approvedEducationEntries": sum(1 for e in knowledge_entries if e.get("reviewStatus") == "approved"),
            "pendingReviewEducationEntries": sum(1 for e in knowledge_entries if e.get("reviewStatus") == "pending_clinician_review"),
            "unreviewedEducationAllowed": allow_unreviewed_education,
            "liveFaqs": len(faqs),
            "liveLocalities": len(localities),
            "liveRegionalTerms": len(regional_terms),
        },
        "policy": {
            "feeAmount": fee_amount,
            "feeDisplay": fee_display,
            "followUpDays": follow_up_days,
            "followUpIncluded": follow_up_included,
            "fee": f"{fee_display} dermatologist consultation at either Jammu branch.",
            "followUp": fee_note if follow_up_included else "Follow-up terms are confirmed by reception.",
            "confirmation": confirmation_text,
            "preparation": "Bring previous prescriptions, skincare product names and any relevant reports.",
            "preparationChecklist": [
                "Bring previous prescriptions, biopsy/lab reports, or recent dermatology notes",
                "Note the names of creams, face washes, shampoos, or tablets you currently use",
                "Write down 2–3 main questions you want to ask the dermatologist",
                f"Confirm same-day consultation hours with reception before travelling ({fee_display} consultation fee; {follow_up_days}-day same-concern follow-up)",
            ],
        },
        "reception": {
            "primaryMobile": _format_digits_spaced(primary_raw) or "70066 13362",
            "secondaryMobile": _format_digits_spaced(secondary_raw) or "97966 76541",
            "telHref": f"tel:+91{primary_digits or '7006613362'}",
            "whatsappUrl": f"https://wa.me/91{whatsapp_digits or '7006613362'}",
            "bookingUrl": "/book-appointment/",
            "contactUrl": "/contact/",
        },
        "doctor": doctor,
        "doctors": doctors,
        "clinics": clinics,
        "concerns": CONCERN_GROUPS,
        "treatments": treatments,
        "journal": journal,
        "knowledgeEntries": knowledge_entries,
        "faqs": faqs,
        "localities": localities,
        "regionalTerms": regional_terms,
    }


def serve_derma_dew_index(request):
    if not derma_dew_enabled(request):
        raise Http404

    payload = build_derma_dew_payload(request)
    response = JsonResponse(payload)
    response["Cache-Control"] = "private, max-age=30, must-revalidate"
    response["X-Robots-Tag"] = "noindex, nofollow"
    return response
