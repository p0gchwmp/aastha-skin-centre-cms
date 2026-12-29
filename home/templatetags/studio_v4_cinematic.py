import re

from django import template
from home.complete_preview import studio_v4_release_enabled
from home.studio_v4_cinematic import enabled, editorial_image
from home.studio_v4_contextual_media import contextual_photos_enabled, subject_photo, guide_photo
from django.conf import settings

register = template.Library()


@register.simple_tag
def v7_folio_material(key, title=''):
    """Editorial labels only; specialty membership remains owned by v4_topic."""
    material = {
        'acne': {'label': 'Acne & scars', 'mark': 'AC'},
        'pigment': {'label': 'Pigmentation', 'mark': 'PG'},
        'hair': {'label': 'Hair & scalp', 'mark': 'HS'},
        'medical': {'label': 'Medical dermatology', 'mark': 'MD'},
        'laser': {'label': 'Laser care', 'mark': 'LC'},
        'aesthetic': {'label': 'Aesthetic care', 'mark': 'AE'},
    }.get(key, {'label': 'Medical dermatology', 'mark': 'MD'})
    longest_word = max((len(word) for word in re.findall(r'\w+', str(title))), default=0)
    material['title_class'] = ('is-tight-title' if longest_word > 12 else
                               'is-long-title' if len(str(title)) > 34 or longest_word > 10 else '')
    return material


@register.simple_tag(takes_context=True)
def v7_folio(context):
    private_folio = enabled(context.get('request')) and getattr(settings, 'STUDIO_V4_FOLIO_REVIEW', False)
    if not (studio_v4_release_enabled() or private_folio):
        return False
    if context.get('complete_family') != 'treatment' or not context.get('complete_article', {}).get('toc'):
        return False
    from .editorial_studio_v4 import v4_topic
    return not v4_topic(context.get('page'))['is_condition']


@register.simple_tag(takes_context=True)
def v6_atlas(context):
    request = context.get('request')
    return bool(request and request.path == '/' and (
        studio_v4_release_enabled() or (
            enabled(request) and getattr(settings, 'STUDIO_V4_ATLAS_REVIEW', False)
        )
    ))


@register.simple_tag(takes_context=True)
def v5_cinematic(context):
    request = context.get("request")
    return bool(request and (
        (request.path == "/" and studio_v4_release_enabled()) or enabled(request)
    ))


@register.simple_tag(takes_context=True)
def v5_editorial(context, key):
    return subject_photo(key) if contextual_photos_enabled(context.get("request")) else None


@register.simple_tag(takes_context=True)
def v5_guide_photo(context, page, fallback_key=None):
    return guide_photo(page, fallback_key) if contextual_photos_enabled(context.get("request")) else None


@register.simple_tag
def v5_directory_lead(groups):
    for group in groups:
        if group['entries']:
            return {'page': group['entries'][0]['page'], 'group': group['label']}
    return None


@register.simple_tag(takes_context=True)
def v5_cover(context):
    if not contextual_photos_enabled(context.get('request')):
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
    image = guide_photo(page, v4_topic(page)['key'])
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
