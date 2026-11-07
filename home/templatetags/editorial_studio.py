"""Read-only Studio composition: published Wagtail content owns all destinations."""
from django import template
from django.utils.text import slugify
from home.models import TreatmentPage, BlogPage
from .editorial_flagship import flagship_content, flagship_title
register=template.Library()

MEDIA={
 'acne':('skin-hand','Natural skin detail; illustrative editorial photograph'),
 'pigment':('skin-daylight','Skin in daylight; illustrative editorial photograph'),
 'hair':('hair-light','A detail of hair; illustrative editorial photograph'),
 'medical':('skin-texture','Natural skin texture; illustrative editorial photograph'),
 'laser':('cotton-detail','Cotton detail; editorial still life'),
 'aesthetic':('skin-texture','Natural skin texture; illustrative editorial photograph'),
}

@register.simple_tag(takes_context=True)
def studio_content(context):
    data=flagship_content(context)
    for concern in data['concerns']:
        concern['image'],concern['image_alt']=MEDIA[concern['key']]
        concern['intro']=concern.get('scope_intro',concern['intro'])
    data['folios']=[dict(c, title=flagship_title(c['pages'][0].title),page=c['pages'][0]) for c in data['concerns']]
    data['journal']=list(BlogPage.objects.live().public().order_by('path'))[:6]
    data['doctor']=next((d for d in context.get('active_doctors',[]) if d.slug=='dr-cheena-langer'),None)
    return data

@register.simple_tag(takes_context=True)
def studio_physician(context):
    return next((d for d in context.get('active_doctors',[]) if d.slug=='dr-cheena-langer'),None)

@register.filter
def studio_short(value): return flagship_title(value)

@register.filter
def studio_sentence(value):
    import re
    return re.split(r'(?<=[.!?])\s+',str(value).strip(),maxsplit=1)[0]

@register.simple_tag
def studio_photo_for(slug):
    text=str(slug)
    if any(x in text for x in ['hair','scalp','dandruff','alopecia']): return 'comb-study'
    if any(x in text for x in ['pigment','melasma','sun']): return 'skin-daylight'
    if any(x in text for x in ['scar','acne','blackhead']): return 'skin-hand'
    if any(x in text for x in ['laser','peel','mnrf']): return 'cotton-detail'
    return 'notebook-study'

@register.filter
def studio_anchor(value): return slugify(value)

