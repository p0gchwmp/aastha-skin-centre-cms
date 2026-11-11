from django import template
from home.studio_v4_cinematic import enabled, editorial_image
from django.conf import settings

register = template.Library()


@register.simple_tag(takes_context=True)
def v7_folio(context):
    if not enabled(context.get('request')) or not getattr(settings, 'STUDIO_V4_FOLIO_REVIEW', False):
        return False
    if context.get('complete_family') != 'treatment' or not context.get('complete_article', {}).get('toc'):
        return False
    from .editorial_studio_v4 import v4_topic
    return not v4_topic(context.get('page'))['is_condition']


@register.simple_tag(takes_context=True)
def v6_atlas(context):
    request = context.get('request')
    return bool(enabled(request) and request.path == '/'
                and getattr(settings, 'STUDIO_V4_ATLAS_REVIEW', False))


@register.simple_tag(takes_context=True)
def v5_cinematic(context):
    return enabled(context.get("request"))


@register.simple_tag(takes_context=True)
def v5_editorial(context, key):
    return editorial_image(key) if enabled(context.get("request")) else None


@register.simple_tag
def v5_directory_lead(groups):
    for group in groups:
        if group['entries']:
            return {'page': group['entries'][0]['page'], 'group': group['label']}
    return None


@register.simple_tag(takes_context=True)
def v5_cover(context):
    if not enabled(context.get('request')):
        return None
    family = context.get('complete_family')
    page = context.get('page')
    if family == 'journal':
        stories = context.get('complete_journal') or []
        page = stories[0] if stories else None
    elif family not in {'treatment', 'article'}:
        return None
    if not page or page.slug == 'post-acne-dark-marks':
        return None
    from .editorial_studio_v4 import v4_topic
    image = editorial_image(v4_topic(page)['key'])
    if image:
        image['sizes'] = '(max-width: 700px) 90vw, ' + ('48vw' if family == 'journal' else '42vw')
    return image


@register.simple_tag
def v5_exhibitions(exhibitions):
    order = ('hair-fall-treatment', 'eczema-atopic-dermatitis-treatment',
             'pigmentation-treatment', 'laser-hair-reduction', 'acne-treatment')
    def position(exhibit):
        slug = exhibit['pages'][0].slug
        return order.index(slug) if slug in order else len(order)
    return sorted(exhibitions, key=position)
