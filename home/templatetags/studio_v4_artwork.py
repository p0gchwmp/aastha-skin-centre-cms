"""Owner-selected artwork, limited to a deliberate loopback V4 review."""
from django import template
from django.conf import settings
from home.complete_preview import studio_v4_enabled, studio_v4_release_enabled

register = template.Library()
ARTICLE = "/blog/post-acne-dark-marks/"
TREATMENT = "/treatments/acne-scar-treatment/"
REVIEW_PATHS = {"/", "/blog/", ARTICLE, TREATMENT}
PLACEMENTS = {
    "hair": ("p01", "The Architecture of a Strand", "An engraved sweep of hair and a suspended red staircase."),
    "acne-scar-treatment": ("p03", "The Unfolding Folio", "Layered paper folds in forest green, burgundy and ivory."),
}
ALLOWED = {
    "/": {"hair"},
    TREATMENT: {"acne-scar-treatment"},
}


def active(request):
    return bool(
        request and not studio_v4_release_enabled()
        and getattr(settings, "STUDIO_V4_ARTWORK_REVIEW", False)
        and request.path in REVIEW_PATHS and request.GET.get("artwork-study") == "1"
        and studio_v4_enabled(request)
    )


@register.simple_tag(takes_context=True)
def v4_artwork_active(context):
    return active(context.get("request"))


@register.simple_tag(takes_context=True)
def v4_artwork(context, key):
    request = context.get("request")
    if not active(request) or key not in ALLOWED.get(request.path, ()):
        return None
    study, title, alt = PLACEMENTS[key]
    path = f"/__artwork-review/{study}"
    widths = (360, 540, 640, 760, 1086)
    return {
        "id": study, "title": title, "alt": alt, "src": f"{path}-540.webp",
        "srcset": ", ".join(f"{path}-{width}.webp {width}w" for width in widths),
        "mobile_srcset": ", ".join(f"{path}-{width}.avif {width}w" for width in widths[:-1]) if study == "p03" else "",
        "mobile_sizes": "calc(100vw - 66px)",
    }

@register.simple_tag(takes_context=True)
def v4_pih_typography(context):
    request = context.get("request")
    return bool(
        request and request.path in {"/blog/", ARTICLE}
        and (studio_v4_release_enabled() or active(request))
    )


@register.simple_tag(takes_context=True)
def v4_artwork_atlas(context, concerns):
    request = context.get("request")
    if active(request) and request.path == "/":
        # Put the illustrated entry first before the atlas enhancement runs.
        return sorted(concerns, key=lambda concern: concern["key"] != "hair")
    return concerns
