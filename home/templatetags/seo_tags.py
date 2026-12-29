"""Template tags for canonical page-specific metadata and structured data."""

from __future__ import annotations

import json

from bs4 import BeautifulSoup
from django import template

from home.models import ClinicLocation, Doctor, SiteSettings
from home.seo import build_structured_data
from home.seo_clusters import BRANCH_PRIORITY_TREATMENTS, cluster_for_page
from home.seo_metadata import resolve_meta_description, resolve_page_title
from seo_support.schema import enrich_structured_data

register = template.Library()


@register.simple_tag
def seo_topic_cluster(page=None):
    """Return curated topic-cluster links for a treatment guide or Skin Journal article."""
    return cluster_for_page(page)


@register.simple_tag
def seo_branch_priority_treatments():
    """Return verified high-demand treatment links for Jammu clinic branch pages."""
    return [{"url": u, "label": lbl} for u, lbl in BRANCH_PRIORITY_TREATMENTS]


def _extract_visible_faqs(context, site_settings: SiteSettings) -> list[tuple[str, str]]:
    """Collect ONLY genuine visible FAQ items actually rendered on the current page."""

    pairs: list[tuple[str, str]] = []

    booking_faq = context.get("studio_booking_faq") or []
    for item in booking_faq:
        if isinstance(item, (list, tuple)) and len(item) == 2:
            pairs.append((str(item[0]), str(item[1])))

    studio_support = context.get("studio_support") or {}
    clinic = context.get("complete_clinic")
    for item in studio_support.get("faq") or []:
        if not isinstance(item, dict):
            continue
        q = str(item.get("question") or "").strip()
        mode = str(item.get("mode") or "").strip()
        if not q:
            continue
        if mode == "credential":
            ans = "Dr. Cheena Langer, MD Dermatology, Venereology & Leprology, is the consulting dermatologist."
        elif mode == "doctor_hours":
            hours = (
                "11:00 AM–3:00 PM at Karan Nagar / Amphalla"
                if clinic and getattr(clinic, "slug", "") == "karan-nagar"
                else "6:00 PM–8:00 PM at Paloura Chowk"
                if clinic and getattr(clinic, "slug", "") == "paloura"
                else "Karan Nagar 11:00 AM–3:00 PM and Paloura 6:00 PM–8:00 PM"
            )
            ans = f"Published doctor consultation hours are {hours}. Confirm same-day availability with reception before travelling."
        elif mode == "sunday":
            ans = f"Call reception on {site_settings.primary_mobile} to confirm Sunday clinic hours and doctor availability before travelling."
        elif mode == "fee":
            fee = int(site_settings.consultation_fee) if site_settings.consultation_fee else 500
            days = int(site_settings.follow_up_days) if site_settings.follow_up_days else 10
            ans = (
                f"Consultation is ₹{fee}, with one follow-up for the same concern included within {days} days. "
                "Medicines, tests and procedures are separate."
            )
        elif mode == "branches":
            ans = "Dr. Cheena Langer consults at Karan Nagar / Amphalla and Paloura Chowk in Jammu. Confirm availability for your preferred branch with reception."
        else:
            ans = str(item.get("answer") or "").strip()
        if ans:
            pairs.append((q, ans))

    article = context.get("complete_article") or {}
    article_html = str(article.get("html") or "")
    if "<details" in article_html.lower():
        soup = BeautifulSoup(article_html, "html.parser")
        for det in soup.select("details"):
            summary = det.find("summary")
            if not summary:
                continue
            q = summary.get_text(" ", strip=True)
            # Collect visible answer paragraphs inside this <details>
            ans_parts = [
                p.get_text(" ", strip=True)
                for p in det.find_all(["p", "li"])
                if p.get_text(" ", strip=True)
            ]
            ans = " ".join(ans_parts).strip()
            if q and ans and len(pairs) < 8:
                pairs.append((q, ans))

    request = context.get("request")
    if request is not None and request.path == "/locations/" and not context.get("complete_clinic"):
        fee = int(site_settings.consultation_fee) if site_settings.consultation_fee else 500
        days = int(site_settings.follow_up_days) if site_settings.follow_up_days else 10
        pairs.extend([
            (
                "Where can I consult a dermatologist in Jammu at Aastha?",
                "Aastha Skin & Dermato-Cosmetic Centre has two Jammu clinics led by Dr. Cheena Langer (MD Dermatology, Venereology & Leprology): Lane 2, Karan Nagar near Amphalla Chowk (doctor slot 11:00 AM–3:00 PM) and Paloura Chowk (doctor slot 6:00 PM–8:00 PM). Confirm same-day availability with reception.",
            ),
            (
                "What is the consultation fee and follow-up policy?",
                f"Consultation is ₹{fee}, with one follow-up for the same concern included within {days} days. Medicines, tests and procedures are separate.",
            ),
            (
                "Which Aastha branch is closer to Rupnagar, Janipur or Amphalla?",
                "For Rupnagar, Janipur, Muthi, Bantalab and Akhnoor Road, Paloura Chowk is generally more convenient. For Amphalla, Karan Nagar, Gandhi Nagar, Trikuta Nagar, Rehari and Bakshi Nagar, Karan Nagar / Amphalla is generally closer.",
            ),
            (
                "How do I request an appointment at Aastha Skin Centre?",
                f"Submit an appointment request via the booking page, message reception on WhatsApp, or call {site_settings.primary_mobile} / {site_settings.secondary_mobile}. All slots are confirmed directly by reception.",
            ),
        ])

    return pairs


@register.simple_tag(takes_context=True)
def seo_page_title(context, page=None) -> str:
    """Return a clean, deduplicated browser & social title for the current page."""

    request = context.get("request")
    specific_page = getattr(page, "specific", page) if page else None
    site_settings = (
        SiteSettings.for_request(request)
        if request is not None
        else SiteSettings.objects.first()
    )
    return resolve_page_title(specific_page, site_settings, request=request)


@register.simple_tag(takes_context=True)
def seo_meta_description(context, page=None) -> str:
    """Return a concise, verified meta description respecting Wagtail overrides."""

    request = context.get("request")
    specific_page = getattr(page, "specific", page) if page else None
    site_settings = (
        SiteSettings.for_request(request)
        if request is not None
        else SiteSettings.objects.first()
    )
    return resolve_meta_description(specific_page, site_settings, request=request)


@register.simple_tag(takes_context=True)
def seo_schema(context, page=None) -> str:
    """Return compact JSON-LD for every public page, including the homepage."""

    request = context.get("request")
    if request is None:
        return ""

    specific_page = getattr(page, "specific", page) if page else None
    site_settings = SiteSettings.for_request(request)
    clinics = context.get("clinic_locations")
    if clinics is None:
        clinics = ClinicLocation.objects.filter(is_active=True, live=True).order_by(
            "sort_order", "name"
        )
    doctors = context.get("active_doctors")
    if doctors is None:
        doctors = Doctor.objects.filter(is_active=True, live=True).order_by(
            "sort_order", "name"
        )
    clinics = list(clinics)
    doctors = list(doctors)

    configured_origin = context.get("public_site_url", "")
    origin = configured_origin or f"{request.scheme}://{request.get_host()}"
    canonical_url = context.get("canonical_url") or f"{origin}{request.path}"
    canonical_override = getattr(specific_page, "canonical_url_override", "")
    if canonical_override:
        canonical_url = canonical_override

    visible_faqs = _extract_visible_faqs(context, site_settings)

    payload = build_structured_data(
        page=specific_page,
        request=request,
        origin=origin,
        canonical_url=canonical_url,
        site_settings=site_settings,
        clinics=clinics,
        doctors=doctors,
        visible_faqs=visible_faqs,
    )
    payload = enrich_structured_data(
        payload,
        clinics=clinics,
        doctors=doctors,
        request=request,
        origin=origin,
    )
    from home.complete_preview import enabled, page_enabled, studio_v4_release_enabled
    if enabled(request) and not studio_v4_release_enabled() and (
        specific_page is None
        or (specific_page and page_enabled(request, specific_page))
        or request.path == "/"
    ):
        from home.complete_content import verified_review_schema
        payload = verified_review_schema(payload)
    return json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
