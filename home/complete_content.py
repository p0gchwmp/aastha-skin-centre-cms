"""Read-only presentation of published records in the isolated complete review.

ExactPageLayout and StreamFields remain the content authority. No rendered page
writes a record/revision; clinical paragraphs are preserved, not AI rewritten.
"""
from bs4 import BeautifulSoup
from django.utils.safestring import mark_safe
from .models import ExactPageLayout,SiteSettings,TreatmentPage,BlogPage
from .complete_preview import family
from .templatetags.exact_pages import apply_global_facts,normalise_path
from django.utils.text import slugify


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
    for paragraph in list(article.find_all('p')):
        if 'invited faculty' in paragraph.get_text().casefold():
            details=paragraph.find_parent('details')
            paragraph.decompose()
            if details and not details.select('p,ul,ol'):details.decompose()
    first=article.find('p')
    if first and ' '.join(first.get_text(' ',strip=True).split())==' '.join(page.introduction.split()):
        section=first.find_parent('section')
        first.decompose()
        if section and not section.select('p,ul,ol,details,table,img'):
            section.decompose()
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
    # The owner-confirmed qualification supersedes the old seed's MBBS string.
    for text in article.find_all(string=True):
        if 'MBBS, MD Dermatology' in text:
            text.replace_with(text.replace('MBBS, MD Dermatology','MD Dermatology, Venereology & Leprology'))
    return {'html':mark_safe(''.join(str(n) for n in article.contents)),'toc':toc,
            'source':'Published ExactPageLayout, unchanged clinical paragraphs'}


def page_context(page,request):
    slug=page.slug
    kind=family(page)
    photo='hair-texture' if any(t in slug for t in ('hair','alopecia','scalp','dandruff')) else 'skin-daylight' if any(t in slug for t in ('pigment','melasma','vitiligo')) else 'skin-hand' if any(t in slug for t in ('acne','scar')) else 'skin-texture'
    return {'complete_family':kind,'complete_article':published_article(page,request) if kind in {'treatment','article','about','utility'} else {},
            'complete_groups':directory_groups(page,request) if kind=='directory' else [],
            'complete_photo':photo,
            'complete_journal':list(BlogPage.objects.live().public().order_by('path')) if kind in {'journal','article'} else [],
            'complete_area_pages':list(page.get_children().live().public().specific()) if slug=='areas' else [],
            'complete_doctor':getattr(page,'doctor',None),
            'complete_clinic':getattr(page,'clinic',None)}


def directory_groups(page,request):
    """Reuse published catalogue groupings and reconcile new live CMS entries."""
    if type(page).__name__!='ContentIndexPage':return []
    pages=list(TreatmentPage.objects.live().public().order_by('title'))
    layouts={item.path:item.html for item in ExactPageLayout.objects.filter(path__in=[p.url for p in pages],enabled=True)}
    for item in pages:
        item.complete_excerpt=item.introduction
        if item.introduction.startswith('Dermatologist-led assessment and personalised care for '):
            source=BeautifulSoup(layouts.get(item.url,''),'html.parser')
            paragraphs=source.select('article.prose section.article-section p,article.article-stack section.article-section p,.article-stack section.article-section p')
            item.complete_excerpt=next((p.get_text(' ',strip=True) for p in paragraphs
                if p.get_text(' ',strip=True) and not any(term in p.get_text().casefold()
                for term in ('dr. cheena','mbbs','invited faculty','professional cv'))),'')
    by_url={p.url:p for p in pages};seen=set();groups=[]
    layout=ExactPageLayout.objects.filter(path=page.url,enabled=True).first()
    if layout and page.slug in {'treatments','conditions'}:
        soup=BeautifulSoup(layout.html,'html.parser')
        for h in soup.select('h2'):
            section=h.find_parent('section')
            if not section:continue
            entries=[]
            for a in section.select('a[href]'):
                url=normalise_path(a['href'])
                if url in by_url and url not in seen:
                    seen.add(url);entries.append(by_url[url])
            if entries:groups.append({'key':slugify(h.get_text()),'label':h.get_text(' ',strip=True),'pages':entries})
    remaining=[p for p in pages if p.url not in seen]
    if remaining:groups.append({'key':'all-guides','label':'More published treatment guides' if groups else 'Published treatment guides','pages':remaining})
    from .templatetags.editorial_flagship import CONCERNS
    selected=next((c for c in CONCERNS if c[0]==request.GET.get('concern')),None)
    if selected:
        chosen=[p for p in pages if p.slug in selected[4]]
        if chosen:
            selected_ids={p.pk for p in chosen}
            for group in groups:group['pages']=[p for p in group['pages'] if p.pk not in selected_ids]
            groups=[{'key':selected[0],'label':selected[1],'pages':chosen},*[g for g in groups if g['pages']]]
    return groups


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
