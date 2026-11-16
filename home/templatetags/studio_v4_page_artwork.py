from django import template
from home.studio_v4_page_artwork import artwork_for
from home.studio_v4_cystic_artwork import artwork_for as cystic_artwork_for

register = template.Library()


@register.simple_tag(takes_context=True)
def v10_page_artwork(context):
    return cystic_artwork_for(context) or artwork_for(context)
