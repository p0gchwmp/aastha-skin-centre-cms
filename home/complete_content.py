"""Read-only presentation of published records in the isolated complete review.

ExactPageLayout and StreamFields remain the content authority. No rendered page
writes a record/revision; clinical paragraphs are preserved, not AI rewritten.
"""
from bs4 import BeautifulSoup
from django.utils.safestring import mark_safe
from .models import ExactPageLayout,SiteSettings,TreatmentPage,BlogPage
from .complete_preview import family
from .templatetags.exact_pages import apply_global_facts,normalise_path


def published_article(page,request):
    if page.layout_mode=='builder':return {}
    layout=ExactPageLayout.objects.filter(path=normalise_path(page.url or request.path),enabled=True).first()
    if not layout:return {}
    soup=BeautifulSoup(apply_global_facts(layout.html,SiteSettings.for_request(request)),'html.parser')
    article=soup.select_one('article.prose, article.article-stack, .article-stack') or soup.find('article')
    if article is None:
        article=soup.find('main') or soup
        hero=article.select_one('.page-hero')
        if hero:hero.decompose()
    for node in article.select('script,style,h1,.article-cta,.clinic-choice-section,.care-sidebar,.consultation-sidebar'):
        node.decompose()
    toc=[]
    for i,heading in enumerate(article.select('h2'),1):
        anchor=heading.get('id') or f'guide-{i}'
        heading['id']=anchor
        toc.append({'anchor':anchor,'title':heading.get_text(' ',strip=True)})
    for image in article.select('img'):
        image['loading']='lazy';image['decoding']='async'
        image.attrs.pop('style',None);image.attrs.pop('fetchpriority',None)
    for node in article.find_all(True):
        node.attrs.pop('style',None)
    return {'html':mark_safe(''.join(str(n) for n in article.contents)),'toc':toc,
            'source':'Published ExactPageLayout, unchanged clinical paragraphs'}


def page_context(page,request):
    slug=page.slug
    photo='hair-texture' if any(t in slug for t in ('hair','alopecia','scalp','dandruff')) else 'skin-daylight' if any(t in slug for t in ('pigment','melasma','vitiligo')) else 'skin-hand' if any(t in slug for t in ('acne','scar')) else 'skin-texture'
    return {'complete_family':family(page),'complete_article':published_article(page,request),
            'complete_photo':photo,
            'complete_related':list(TreatmentPage.objects.live().public().order_by('path')[:5]),
            'complete_doctor':getattr(page,'doctor',None),
            'complete_clinic':getattr(page,'clinic',None)}


def verified_review_schema(payload):
    """Omit unverified seeded prices/schedules/dates only in this local edition.

    Retain entities, relationships, URLs and breadcrumbs. Neither persisted SEO
    data nor the public schema generator is modified.
    """
    if isinstance(payload,list):return [verified_review_schema(v) for v in payload]
    if not isinstance(payload,dict):return payload
    result={k:verified_review_schema(v) for k,v in payload.items() if k not in {
        'priceRange','price','offers','aggregateRating','review','award',
        'openingHours','openingHoursSpecification','datePublished','dateModified'}}
    if result.get('@type')=='Physician' and 'Cheena' in result.get('name',''):
        result['honorificSuffix']='MD Dermatology, Venereology & Leprology'
    return result
