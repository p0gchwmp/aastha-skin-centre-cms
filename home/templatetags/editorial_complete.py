"""Read-only presentation helpers for the isolated complete workbench."""
from django import template
register=template.Library()

@register.filter
def complete_label(page):
    return {'blog':'Skin journal','treatments':'Treatments','conditions':'Concerns','locations':'Jammu clinics','areas':'Area information'}.get(page.slug,page.title)

@register.simple_tag(takes_context=True)
def complete_document_title(context):
    page=context.get('page');value=(getattr(page,'seo_title','') or getattr(page,'title','')).strip()
    from home.models import SiteSettings
    short=SiteSettings.for_request(context['request']).short_name
    return value if value.casefold().endswith(short.casefold()) else f'{value} | {short}'
def enrich_home(content):
    photos=['skin-hand','skin-daylight','hair-texture','skin-texture','skin-hand','cotton-detail']
    for concern,photo in zip(content['concerns'],photos):
        concern['scope_intro']=concern['intro']
        concern['image']=photo
        concern['image_alt']='Illustrative natural detail, not an Aastha patient, procedure or result'
        if concern['pages'][0].introduction:
            concern['intro']=concern['pages'][0].introduction
    for exhibit,photo in zip(content['exhibitions'],['skin-hand','skin-daylight','hair-texture','skin-texture','cotton-detail']):
        exhibit['image']=photo
        exhibit['description']=exhibit['pages'][0].introduction
    for stage,photo in zip(content['care'],['skin-hand','skin-texture','cotton-detail','skin-daylight','hair-texture']):
        stage['image']=photo
    for plate,photo in zip(content['journal_plates'],['skin-texture','skin-daylight','cotton-detail']):
        plate['image']=photo
