from django import template
from django.conf import settings
from home.studio_v4_visual_pilots import enabled,asset,category_theme
register=template.Library()
@register.simple_tag(takes_context=True)
def v8_visual(context):return enabled(context.get('request'))
@register.simple_tag(takes_context=True)
def v8_page(context):
 request=context.get('request')
 return bool(enabled(request) and (request.path in ('/','/treatments/','/conditions/') or v8_article(context)))
@register.simple_tag(takes_context=True)
def v8_article(context):return bool(enabled(context.get('request')) and getattr(settings,'STUDIO_V4_MEDICAL_ART_REVIEW',False) and getattr(context.get('page'),'slug','')=='whiteheads' and context.get('complete_family')=='article')
@register.simple_tag
def v8_art(key):return asset(key)
@register.simple_tag
def v9_category(kind,key):return category_theme(kind,key)
