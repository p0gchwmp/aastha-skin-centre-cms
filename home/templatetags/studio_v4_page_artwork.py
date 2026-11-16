from django import template
from home.studio_v4_page_artwork import artwork_for

register = template.Library()


@register.simple_tag(takes_context=True)
def v10_page_artwork(context):
    return artwork_for(context)
