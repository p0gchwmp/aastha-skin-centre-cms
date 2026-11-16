"""Read-only imagery inventory from published pages in the isolated local CMS fixture."""
from pathlib import Path
import hashlib,json,os,sys,subprocess
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
sys.stdout.reconfigure(encoding='utf-8')
os.environ.pop('DATABASE_URL',None)
os.environ.update(DJANGO_SETTINGS_MODULE='tools.studio_v4_page_artwork_settings',AASTHA_STUDIO_V4='1',AASTHA_EDITORIAL_V37='1')
import django
django.setup()
from django.conf import settings
from django.test import Client,override_settings
from wagtail.models import Page,Revision
from bs4 import BeautifulSoup
from home.complete_preview import family
from home.templatetags.editorial_studio_v4 import v4_topic

def imagery(soup):
    result=[]
    for img in soup.select('main img[src]'):
        figure=img.find_parent('figure');caption=figure.find('figcaption')if figure else None
        result.append({'src':img.get('src'),'srcset':img.get('srcset',''),'alt':img.get('alt',''),
          'caption':caption.get_text(' ',strip=True)[:350]if caption else '',
          'width':img.get('width'),'height':img.get('height'),
          'picture_sources':[{'type':x.get('type'),'media':x.get('media'),'srcset':x.get('srcset')}for x in img.parent.find_all('source')]if img.parent.name=='picture'else []})
    return result

def main():
    out=ROOT/'audit-artifacts/curated-visual-expansion-2026-11-17';out.mkdir(parents=True,exist_ok=True)
    assert settings.DATABASES['default']['ENGINE']=='django.db.backends.sqlite3'
    assert 'page-artwork-studies'in str(settings.DATABASES['default']['NAME'])
    count=Revision.objects.count();client=Client(HTTP_HOST='localhost');rows=[]
    pages=[p for p in Page.objects.live().public().order_by('path').specific()if p.depth>=2 and p.get_url()]
    for page in pages:
        route=page.get_url();response=client.get(route);assert response.status_code==200
        current=BeautifulSoup(response.content,'html.parser')
        with override_settings(STUDIO_V4_CINEMATIC_REVIEW=False,STUDIO_V4_PAGE_ARTWORK_REVIEW=False,STUDIO_V4_VISUAL_PILOTS=False):
            baseline=BeautifulSoup(client.get(route).content,'html.parser')
        topic=v4_topic(page)
        rows.append({'url':route,'title':page.title,'heading':current.h1.get_text(' ',strip=True)if current.h1 else page.title,'model':page.__class__.__name__,'family':family(page),
          'clinical_subject':topic['key'],'condition_chapter':topic['is_condition'],
          'live':page.live,'local_area_hold':route.startswith('/areas/'),
          'private_v4_images':imagery(current),'noncandidate_v4_images':imagery(baseline),
          'type_cover':bool(current.select_one('.v4-pih-plate')),
          'private_study':current.select_one('[data-page-artwork]').get('data-page-artwork')if current.select_one('[data-page-artwork]')else None,
          'clinical_prose_sha256':hashlib.sha256(str(current.select_one('article.st-prose')).encode()).hexdigest(),
          'canonical':str(current.select_one('link[rel=canonical]')),'schema_sha256':hashlib.sha256(''.join(x.get_text()for x in current.select('script[type="application/ld+json"]')).encode()).hexdigest()})
    for route in ['/search/','/search/?query=acne','/not-a-published-page/']:
        response=client.get(route);s=BeautifulSoup(response.content,'html.parser');rows.append({'url':route,'title':s.h1.get_text(' ',strip=True)if s.h1 else 'Missing heading','family':'search'if route.startswith('/search/')else'404','status':response.status_code,'local_area_hold':False,'private_v4_images':imagery(s),'noncandidate_v4_images':[],'supplemental':True})
    assert Revision.objects.count()==count
    result={'sourceSha':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'fixture':'Isolated source-derived local Wagtail published snapshot; not a live production database audit.','published_rows':len(pages),'supplemental_rows':3,'revisions_unchanged':True,'rows':rows}
    (out/'rendered-pages.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(f'{len(pages)} live/public local Wagtail pages +3 search/404 states; revisions unchanged.')
    for r in rows:
        print(r['url'],r['family'],r.get('condition_chapter',''),r['title'],'|',','.join(sorted({x['src'].split('/')[-1]for x in r['private_v4_images']})))

if __name__=='__main__':main()
