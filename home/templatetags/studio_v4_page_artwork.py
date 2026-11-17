from django import template
from home.studio_v4_page_artwork import artwork_for
from home.studio_v4_cystic_artwork import artwork_for as cystic_artwork_for
from home.studio_v4_eruptions_artwork import artwork_for as eruptions_artwork_for
from home.studio_v4_psoriasis_artwork import artwork_for as psoriasis_artwork_for
from home.studio_v4_co2_artwork import artwork_for as co2_artwork_for

register = template.Library()


@register.simple_tag(takes_context=True)
def v10_page_artwork(context):
    return co2_artwork_for(context) or psoriasis_artwork_for(context) or eruptions_artwork_for(context) or cystic_artwork_for(context) or artwork_for(context)
