"""Reading navigation from published headings and explicit links, never clinical copy generation."""
from urllib.parse import urlsplit
from bs4 import BeautifulSoup
from .models import BlogPage, TreatmentPage, ConditionPage


def available(page):
    return (page.live and not getattr(page, 'noindex', False)
            and not getattr(page, 'hide_from_internal_search', False)
            and page.url and '/areas/' not in page.url)


def linked_reading(page, article):
    paths=[]
    parts=page.get_url_parts()
    origin=urlsplit(parts[1]).netloc if parts else ''
    current_path=urlsplit(page.url or '').path.rstrip('/')+'/'
    for link in BeautifulSoup(str(article.get('html','')), 'html.parser').select('a[href]'):
        href=urlsplit(link['href'])
        if href.scheme not in {'','http','https'} or (href.netloc and href.netloc!=origin) or not href.path.startswith(('/blog/','/treatments/','/conditions/')):
            continue
        path=href.path.rstrip('/')+'/'
        if path not in paths and path!=current_path:paths.append(path)
    slugs=[p.strip('/').split('/')[-1] for p in paths]
    found={}
    for model in (BlogPage,TreatmentPage,ConditionPage):
        for item in model.objects.live().public().filter(slug__in=slugs).exclude(pk=page.pk):
            path=urlsplit(item.url or '').path.rstrip('/')+'/'
            if available(item) and path in paths:found[path]=item
    result=[found[path]for path in paths if path in found]
    # Existing CMS category relationships may fill a gap; visual/moodboard topic keys cannot.
    categories=list(page.categories.values_list('id',flat=True))
    if categories and len(result)<3:
        for model in (BlogPage,TreatmentPage):
            for item in model.objects.live().public().filter(categories__in=categories).exclude(pk=page.pk).distinct().order_by('path'):
                if available(item) and all(p.pk!=item.pk for p in result):result.append(item)
                if len(result)>=3:break
            if len(result)>=3:break
    result.sort(key=lambda p: not isinstance(p,BlogPage))
    return [{'page':p,'url':p.url,'title':p.title,'kind':'Journal article'if isinstance(p,BlogPage)else'Published guide'}for p in result[:3]]


def reading_room(context):
    page=context.get('page');article=context.get('complete_article')or{}
    if not isinstance(page,BlogPage) or not available(page) or len(article.get('toc',[]))<2:
        return None
    return {'sections':article['toc'],'related':linked_reading(page,article)}
