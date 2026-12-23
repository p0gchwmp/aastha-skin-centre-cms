"""Read-only presentation of published records in the isolated complete review.

ExactPageLayout and StreamFields remain the content authority. No rendered page
writes a record/revision; clinical paragraphs are preserved, not AI rewritten.
"""
from bs4 import BeautifulSoup
from django.utils.safestring import mark_safe
from .models import BlogPage, ConditionPage, ExactPageLayout, SiteSettings, TreatmentPage
from .complete_preview import family, studio_v4_renderer_enabled
from .studio_v4_content import supporting_content
from .templatetags.exact_pages import apply_global_facts,normalise_path
from django.utils.text import slugify


def published_article(page,request, *, editorial_chapters=False):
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
            section = paragraph.find_parent('section', class_='article-section')
            paragraph.decompose()
            if details and not details.select('p,ul,ol'):details.decompose()
            elif section and not section.select('p,ul,ol,details,table,figure'):
                section.decompose()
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
        title=heading.get_text(' ',strip=True)
        toc.append({'anchor':anchor,'title':title})
        if editorial_chapters:
            words = title.casefold()
            kind = (
                'questions' if 'frequently asked' in words or words == 'faq' else
                'aftercare' if any(term in words for term in ('aftercare', 'recovery')) else
                'assessment' if any(term in words for term in ('assess', 'suitab', 'diagnos', 'eligible')) else
                'care' if 'how care is planned' in words else ''
            )
            section = heading.find_parent('section', class_='article-section')
            if kind and section and len(section.find_all('h2')) == 1:
                section['data-guide-part'] = kind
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
    studio_support = supporting_content(page, request, kind) if (
        kind in {'booking', 'doctor', 'location', 'about'} and studio_v4_renderer_enabled(request)
    ) else {}
    photo='hair-texture' if any(t in slug for t in ('hair','alopecia','scalp','dandruff')) else 'skin-daylight' if any(t in slug for t in ('pigment','melasma','vitiligo')) else 'skin-hand' if any(t in slug for t in ('acne','scar')) else 'skin-texture'
    return {'complete_family':kind,'complete_article':published_article(
                page,request,editorial_chapters=kind=='treatment' and studio_v4_renderer_enabled(request)
            ) if kind in {'treatment','article','about','utility'} else {},
            'complete_groups':directory_groups(page,request) if kind=='directory' else [],
            'studio_support': studio_support,
            'studio_booking_faq': studio_support.get('faq', []) if kind == 'booking' else [],
            'complete_photo':photo,
            'complete_journal':list(BlogPage.objects.live().public().order_by('path')) if kind in {'journal','article'} else [],
            'complete_area_pages':list(page.get_children().live().public().specific()) if slug=='areas' else [],
            'complete_doctor':getattr(page,'doctor',None),
            'complete_clinic':getattr(page,'clinic',None)}


def directory_groups(page,request):
    """Reuse published catalogue groupings and reconcile new live CMS entries."""
    if type(page).__name__!='ContentIndexPage':return []
    studio = studio_v4_renderer_enabled(request)
    pages=list(TreatmentPage.objects.live().public().order_by('title'))
    concerns = studio and page.index_kind == 'conditions'
    if concerns:
        pages.extend(ConditionPage.objects.child_of(page).live().public().order_by('title'))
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
            if studio and 'hub-category' not in section.get('class', []):
                continue
            entries=[]
            for a in section.select('a[href]'):
                if studio and 'hub-link' not in a.get('class', []):
                    continue
                url=normalise_path(a['href'])
                if url not in by_url or (not studio and url in seen):
                    continue
                seen.add(url)
                item = by_url[url]
                if studio:
                    label = a.find('strong')
                    description = a.find('span')
                    entries.append({
                        'page': item,
                        'label': label.get_text(' ', strip=True) if label else '',
                        'description': description.get_text(' ', strip=True) if description else '',
                    })
                else:
                    entries.append(item)
            if entries:
                group = {'key':slugify(h.get_text()),'label':h.get_text(' ',strip=True)}
                if studio:
                    intro = h.find_next_sibling('p')
                    group.update(entries=entries, introduction=intro.get_text(' ', strip=True) if intro else '')
                else:
                    group['pages'] = entries
                groups.append(group)
    remaining=[p for p in pages if p.url not in seen]
    from .templatetags.editorial_flagship import CONCERNS
    selected=next((c for c in CONCERNS if c[0]==request.GET.get('concern')),None)
    if studio:
        # A concern label is a way into a guide. Multiple labels can share
        # one published page and retain their own wording and category.
        if concerns and groups:
            remaining = [item for item in remaining if isinstance(item, ConditionPage)]
        if remaining:
            groups.append({
                'key': 'all-guides', 'label': 'More published guides' if groups else 'Published guides',
                'entries': [{'page': item} for item in remaining],
            })
        if selected:
            chosen = [item for item in pages if item.slug in selected[4]]
            if chosen:
                groups.insert(0, {
                    'key': selected[0], 'label': selected[1],
                    'entries': [{'page': item} for item in chosen],
                })
        return groups

    if remaining:groups.append({'key':'all-guides','label':'More published treatment guides' if groups else 'Published treatment guides','pages':remaining})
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
    kinds=result.get('@type',[])
    if 'Physician' in ([kinds] if isinstance(kinds,str) else kinds) and 'Cheena' in result.get('name',''):
        result['honorificSuffix']='MD Dermatology, Venereology & Leprology'
    return result
