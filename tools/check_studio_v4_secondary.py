"""Read-only secondary-page parity and protected Reading Room/media contracts."""
from pathlib import Path
import json,os,sys,subprocess
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));sys.stdout.reconfigure(encoding='utf-8')
os.environ.pop('DATABASE_URL',None);os.environ.update(DJANGO_SETTINGS_MODULE='tools.studio_v4_selected_articles_settings',AASTHA_EDITORIAL_V37='1',AASTHA_STUDIO_V4='1')
import django
django.setup()
from django.test import Client,override_settings
from django.conf import settings
from wagtail.models import Revision
from bs4 import BeautifulSoup
OUT=ROOT/'audit-artifacts/secondary-pages-2026-11-17';BASE='c628259eb9c7b44cfaa11402c87a158fc1ad47fd'


def main():
    assert settings.DATABASES['default']['ENGINE']=='django.db.backends.sqlite3'and'page-artwork-studies'in str(settings.DATABASES['default']['NAME'])
    before=json.loads((OUT/'baseline-source.json').read_text(encoding='utf-8'));client=Client(HTTP_HOST='localhost');count=Revision.objects.count();articles=[]
    for route,original in before.items():
        response=client.get(route);assert response.status_code==200,route;s=BeautifulSoup(response.content,'html.parser')
        now={'title':str(s.title),'description':str(s.select_one('meta[name=description]')),'canonical':str(s.select_one('link[rel=canonical]')),'schema':[n.get_text()for n in s.select('script[type="application/ld+json"]')],'h1':[n.get_text()for n in s.select('h1')]}
        for key,value in now.items():assert value==original[key],(route,key)
        article=s.select_one('article.st-prose')
        if article:
            classes=article.get('class',[]);article['class']=[c for c in classes if c!='v11-article'];assert str(article)==original['article'],(route,'clinical article HTML')
        room=s.select_one('[data-reading-room]')
        if room:
            assert len(room.select('[data-reading-link]'))==len(room.select('article.st-prose h2'))
            related=[a['href']for a in s.select('.v11-related-spread h3 a')];assert all(u in before and '/areas/'not in u for u in related)
            articles.append({'route':route,'sections':len(room.select('[data-reading-link]')),'sourceBackedRelated':related})
    assert len(articles)==10
    with override_settings(ALLOWED_HOSTS=['www.aasthaskincentre.in']):
        public=Client(HTTP_HOST='www.aasthaskincentre.in')
        for prefix in ['co2','psoriasis','cystic','eruptions']:assert public.get('/__'+prefix+'-artwork/original.png?review=1').status_code==404
        for slug in ['post-acne-dark-marks']:
            s=BeautifulSoup(public.get('/blog/'+slug+'/').content,'html.parser');assert not s.select('[data-page-artwork]')
    protected=['frontend/src/studio-v4-reading-room.js','frontend/src/studio-v4-navigation.js','frontend/src/studio-v4.js','frontend/src/studio.js','home/studio_v4_reading_room.py','home/templates/home/studio_v4/reading.html','home/templates/home/studio_v4/reading-room/compass.html','home/templates/home/studio_v4/reading-room/related.html','home/templates/home/studio_v4/about.html','home/templates/home/studio_v4/doctor.html','home/templates/home/studio_v4/location.html','home/templates/home/studio_v4/homepage.html','home/templates/home/studio_v4/doctor-hours.html','search/views.py','home/models.py','home/complete_content.py','home/templates/home/studio_v4/journal.html','frontend/src/studio-v4-journal.js','frontend/src/studio-v4-atlas.js','frontend/src/studio-v4-clinical-folio.js','frontend/src/studio-v4-cinematic.js','home/studio_v4_cinematic.py','home/studio_v4_page_artwork.py','home/studio_v4_cystic_artwork.py','home/studio_v4_eruptions_artwork.py','home/studio_v4_psoriasis_artwork.py','home/studio_v4_co2_artwork.py','home/static/js/appointment-form-controller.js','docs/cystic-acne-pilot/PHOTOGRAPHY_HANDOFF.md','frontend/package.json','frontend/package-lock.json']
    assert not subprocess.check_output(['git','diff',BASE,'--',*protected]);assert Revision.objects.count()==count
    # Preserve actual clinic/reception/physician facts and untouched page compositions.
    import urllib.request
    fact_selectors={'/contact/':['.v4-reception-channels a','.v4-contact-branches address','.v4-contact-branches article>p','.v4-contact-branches nav a'], '/locations/':['.v3-visit-card address','.v3-visit-card dl','.v3-visit-confirm','.v3-visit-actions a'], '/locations/karan-nagar/':['.v4-branch-address address','.v4-branch-hours dl'], '/locations/paloura/':['.v4-branch-address address','.v4-branch-hours dl']}
    facts=[]
    for route,selectors in fact_selectors.items():
        old=BeautifulSoup(urllib.request.urlopen('http://127.0.0.1:9011'+route).read(),'html.parser');new=BeautifulSoup(client.get(route).content,'html.parser')
        for selector in selectors:
            extract=lambda soup:[(n.get_text(' ',strip=True),n.get('href')) for n in soup.select(selector)]
            assert extract(old)==extract(new),(route,selector);facts.append({'route':route,'selector':selector,'status':'EXACT PARITY'})
    for route in ['/about/','/dr-cheena-langer/','/locations/karan-nagar/','/locations/paloura/','/blog/post-acne-dark-marks/','/']:
        old=BeautifulSoup(urllib.request.urlopen('http://127.0.0.1:9011'+route).read(),'html.parser').select_one('main');new=BeautifulSoup(client.get(route).content,'html.parser').select_one('main')
        assert str(old)==str(new),(route,'protected rendered main')
    for route in ['/search/','/search/?query=acne','/search/?query=zzzznomatchingpage','/not-a-published-page/']:
        old=BeautifulSoup(urllib.request.urlopen('http://127.0.0.1:9011'+route).read() if 'not-a-' not in route else b'','html.parser') if 'not-a-'not in route else None
        response=client.get(route);new=BeautifulSoup(response.content,'html.parser')
        if old:
            for selector in ['title','meta[name=robots]','link[rel=canonical]','h1']:
                if selector=='link[rel=canonical]':
                    from urllib.parse import urlsplit
                    extract=lambda soup:[(urlsplit(n['href']).path,urlsplit(n['href']).query)for n in soup.select(selector)]
                    assert extract(old)==extract(new),(route,selector)
                else:assert [str(n)for n in old.select(selector)]==[str(n)for n in new.select(selector)],(route,selector)
            assert [(n['href'],n.get_text(strip=True))for n in old.select('.v4-search-results article h2 a')]==[(n['href'],n.get_text(strip=True))for n in new.select('.v4-search-results article h2 a')]
        else:assert response.status_code==404 and 'Page not found' in new.h1.get_text()
    result={'clinicFacts':facts,'protectedRenderedMain':'EXACT PARITY','sourceSha':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'trackedDirty':bool(subprocess.check_output(['git','diff','--name-only']).strip()),'baseline':BASE,'releaseRoutes':len(before),'heldAreaRoutesNotIncluded':19,'clinicalArticleHtmlAndH1MetadataSchema':'EXACT PARITY','articles':articles,'rightsAndArchivedMediaGates':'PASS','wagtailRevisionsUnchanged':True,'protectedSourcesUnchanged':protected,'newDependencies':0}
    (OUT/'source-review.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(f'PASS: {len(before)} release-route metadata/schema; all clinical article HTML exact;10 Reading Rooms; public artwork gates and protected sources unchanged.')


if __name__=='__main__':main()
