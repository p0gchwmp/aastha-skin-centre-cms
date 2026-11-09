"""Route-aware, read-only navigation for the optional V4 review guide."""
from django import template
from django.conf import settings
from wagtail.models import Page, Site

from home.complete_preview import studio_v4_enabled, studio_v4_release_enabled

register = template.Library()

DESTINATIONS = {
    "skin": ("conditions", "Skin concerns"),
    "hair": ("conditions/hair-loss", "Hair & scalp"),
    "care": ("treatments", "Treatments"),
    "doctor": ("dr-cheena-langer", "Meet Dr. Cheena Langer"),
    "journal": ("blog", "Skin journal"),
    "locations": ("locations", "Jammu clinics"),
    "karan": ("locations/karan-nagar", "Karan Nagar / Amphalla"),
    "paloura": ("locations/paloura", "Paloura Chowk"),
    "booking": ("book-appointment", "Request a consultation"),
    "reception": ("contact", "Contact reception"),
}
CONTEXT = {
    "home": ("Where would you like to start?", ("skin", "doctor", "booking")),
    "concern": ("Explore a concern", ("care", "hair", "doctor")),
    "directory": ("Explore a concern", ("skin", "hair", "care")),
    "treatment": ("From reading to consultation", ("doctor", "skin", "booking")),
    "journal": ("Keep reading and exploring", ("skin", "care", "doctor")),
    "article": ("Keep reading and exploring", ("journal", "skin", "doctor")),
    "doctor": ("Plan a visit with Dr. Langer", ("locations", "booking", "reception")),
    "locations": ("Plan your visit", ("karan", "paloura", "reception")),
    "location": ("Plan your visit", ("locations", "booking", "reception")),
    "booking": ("Prepare for your visit", ("locations", "doctor", "reception")),
    "contact": ("Find the right clinic", ("karan", "paloura", "booking")),
}

GUIDE_CATEGORIES = (
    ("skin", "Concerns", "Start with a skin or hair concern.", ("skin", "hair", "journal")),
    ("care", "Treatments", "Read the published treatment guides.", ("care",)),
    ("clinics", "Clinics", "Find both Jammu clinics and their consultation hours.", ("locations", "karan", "paloura")),
    ("visit", "Booking", "Plan a consultation or contact reception.", ("booking", "reception", "doctor")),
)
GUIDE_CATEGORY_BY_ROUTE = {
    route: key for key, _, _, routes in GUIDE_CATEGORIES for route in routes
}


@register.simple_tag(takes_context=True)
def v4_creative_enabled(context):
    return studio_v4_release_enabled() or v4_creative_review(context)


@register.simple_tag(takes_context=True)
def v4_creative_review(context):
    request = context.get("request")
    return bool(
        request and not studio_v4_release_enabled()
        and getattr(settings, "STUDIO_V4_CREATIVE_REVIEW", False)
        and studio_v4_enabled(request)
    )


@register.simple_tag(takes_context=True)
def v4_booking_avatar_variant(context):
    request = context.get("request")
    if request and v4_creative_review(context) and request.GET.get("avatar") == "bloom":
        return "bloom"
    return "dew"


@register.simple_tag(takes_context=True)
def v4_character_enabled(context):
    if studio_v4_release_enabled():
        return getattr(settings, "STUDIO_V4_DERMA_DEW", False)
    return v4_creative_review(context)


@register.simple_tag(takes_context=True)
def v4_guide(context):
    request = context.get("request")
    if not request or not v4_creative_enabled(context):
        return {}
    site = Site.find_for_request(request)
    if not site:
        return {}
    root = site.root_page.url_path
    paths = {key: f"{root}{slug}/" for key, (slug, _) in DESTINATIONS.items()}
    pages = {
        page.url_path: page
        for page in Page.objects.live().public().filter(url_path__in=paths.values())
    }
    links = {}
    current = context.get("page")
    for key, path in paths.items():
        page = pages.get(path)
        if not page:
            continue
        url = page.get_url(request=request)
        if url and url != request.path:
            links[key] = (url, DESTINATIONS[key][1], GUIDE_CATEGORY_BY_ROUTE[key])
    if "hair" not in links and "care" in links:
        # The treatment directory has a verified, shareable hair category.
        links["hair"] = (links["care"][0] + "?concern=hair", DESTINATIONS["hair"][1], "skin")

    family = context.get("complete_family") or "home"
    if current and current.url_path.startswith(root + "conditions/"):
        family = "concern"
    title, suggested = CONTEXT.get(family, CONTEXT["home"])
    primary = [links[key] for key in suggested if key in links]
    secondary = [link for key, link in links.items() if key not in suggested]
    categories = [
        {"key": key, "label": label, "intro": intro,
         "links": [links[route] for route in routes if route in links]}
        for key, label, intro, routes in GUIDE_CATEGORIES
        if key == "visit" or any(route in links for route in routes)
    ]
    return {"title": title, "primary": primary, "secondary": secondary, "categories": categories}
