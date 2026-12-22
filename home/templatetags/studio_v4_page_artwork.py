from django import template
from django.conf import settings
from home import studio_v4_cystic_artwork, studio_v4_eruptions_artwork
from home.studio_v4_page_artwork import artwork_for
from home.studio_v4_cystic_artwork import artwork_for as cystic_artwork_for
from home.studio_v4_eruptions_artwork import artwork_for as eruptions_artwork_for
from home.studio_v4_psoriasis_artwork import artwork_for as psoriasis_artwork_for
from home.studio_v4_co2_artwork import artwork_for as co2_artwork_for

register = template.Library()


@register.simple_tag(takes_context=True)
def v10_page_artwork(context):
    return co2_artwork_for(context) or psoriasis_artwork_for(context) or eruptions_artwork_for(context) or cystic_artwork_for(context) or artwork_for(context)


@register.simple_tag(takes_context=True)
def v13_journal_plate(context, story):
    """Small private previews of the two owner-selected article plates."""
    request = context.get("request")
    if not context.get("studio_v4_premium") or not request or request.path != "/blog/":
        return None
    if (story.slug == "cystic-acne" and studio_v4_cystic_artwork.enabled(request)
            and getattr(settings, "STUDIO_V4_CYSTIC_CANDIDATE", "") == "E2"):
        return {
            "prefix": studio_v4_cystic_artwork.PREFIX,
            "title": "The Narrow Bearing",
            "alt": "A dark faceted sculpture balanced on a slender ivory arch.",
            "width": 1448, "height": 1086,
        }
    if (story.slug == "acne-like-eruptions" and studio_v4_eruptions_artwork.enabled(request)
            and getattr(settings, "STUDIO_V4_ERUPTIONS_CANDIDATE", "") == "F2"):
        return {
            "prefix": studio_v4_eruptions_artwork.PREFIX,
            "title": "Similar Form, Different Material",
            "alt": "A chalk-coloured porcelain fold intertwined with dark blue linen.",
            "width": 1536, "height": 1024,
        }
    return None
