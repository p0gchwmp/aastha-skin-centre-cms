"""Read-only parity for all locally published release routes affected by shared navigation."""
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
OUT=ROOT/'audit-artifacts/reading-room-2026-11-17';BASE='81ad24b4db95d160a0bfc5d7425149b375e62c6e'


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
    protected=['home/models.py','home/complete_content.py','home/templates/home/studio_v4/journal.html','frontend/src/studio-v4-journal.js','frontend/src/studio-v4-atlas.js','frontend/src/studio-v4-clinical-folio.js','frontend/src/studio-v4-cinematic.js','home/studio_v4_cinematic.py','home/studio_v4_page_artwork.py','home/studio_v4_cystic_artwork.py','home/studio_v4_eruptions_artwork.py','home/studio_v4_psoriasis_artwork.py','home/studio_v4_co2_artwork.py','home/static/js/appointment-form-controller.js','docs/cystic-acne-pilot/PHOTOGRAPHY_HANDOFF.md','frontend/package.json','frontend/package-lock.json']
    assert not subprocess.check_output(['git','diff',BASE,'--',*protected]);assert Revision.objects.count()==count
    result={'sourceSha':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'trackedDirty':bool(subprocess.check_output(['git','diff','--name-only']).strip()),'baseline':BASE,'releaseRoutes':len(before),'heldAreaRoutesNotIncluded':19,'clinicalArticleHtmlAndH1MetadataSchema':'EXACT PARITY','articles':articles,'rightsAndArchivedMediaGates':'PASS','wagtailRevisionsUnchanged':True,'protectedSourcesUnchanged':protected,'newDependencies':0}
    (OUT/'source-review.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(f'PASS: {len(before)} release-route metadata/schema; all clinical article HTML exact;10 Reading Rooms; public artwork gates and protected sources unchanged.')


if __name__=='__main__':main()
