"""Read-only published-content parity, rights gates and incremental bundle accounting."""
from pathlib import Path
import hashlib,json,os,subprocess,sys,zlib
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
os.environ.pop('DATABASE_URL',None)
os.environ.update(DJANGO_SETTINGS_MODULE='tools.studio_v4_visual_pilots_settings',AASTHA_STUDIO_V4='1',AASTHA_EDITORIAL_V37='1')
import django
django.setup()
from django.conf import settings
from django.test import Client,override_settings
from wagtail.models import Page,Revision
from bs4 import BeautifulSoup

def main():
 assert settings.DATABASES['default']['ENGINE']=='django.db.backends.sqlite3'
 out=ROOT/'audit-artifacts/premium-visual-corrections';client=Client(HTTP_HOST='localhost');revisions=Revision.objects.count();rows=[]
 for page in Page.objects.live().public().order_by('path').specific():
  route=page.get_url()
  if not route or page.depth<2:continue
  with override_settings(STUDIO_V4_VISUAL_PILOTS=False):before=BeautifulSoup(client.get(route).content,'html.parser')
  response=client.get(route);after=BeautifulSoup(response.content,'html.parser')
  assert response.status_code==200,(route,response.status_code)
  for selector in ['title','link[rel="canonical"]','meta[name="description"]','article.st-prose','[data-v7-folio]','[data-v6-atlas]']:
   assert str(before.select_one(selector))==str(after.select_one(selector)),(route,selector)
  assert [s.get_text() for s in before.select('script[type="application/ld+json"]')]==[s.get_text()for s in after.select('script[type="application/ld+json"]')],route
  for selector in ['[data-v4-directory-entry] h3 a','#treatment-exhibition .st-rail a']:
   assert [(a.get_text(' ',strip=True),a['href'])for a in before.select(selector)]==[(a.get_text(' ',strip=True),a['href'])for a in after.select(selector)],(route,selector)
  rows.append({'route':route,'prose_metadata_schema_accepted_components_equal':True,'pilot_count':len(after.select('[data-v8-pilot]')),'directory_entries':len(after.select('[data-v4-directory-entry]'))})
 assert Revision.objects.count()==revisions
 with override_settings(STUDIO_V4_VISUAL_PILOTS=False):assert client.get('/__visual-pilot/exhibition-640.webp').status_code==404
 with override_settings(STUDIO_V4_MEDICAL_ART_REVIEW=False):assert client.get('/__visual-pilot/whiteheads-640.webp').status_code==404
 booking=BeautifulSoup(client.get('/book-appointment/').content,'html.parser');text=booking.get_text(' ',strip=True)
 assert '₹500'in text and ('10 days'in text or 'ten days'in text) and booking.select_one('input[name="consent"][required]')
 bundles=[]
 for file in [* (ROOT/'home/static/ui/chunks').glob('studio-v4-visual-pilots-*.js'),ROOT/'home/static/css/studio-v4-visual-pilots.css']:
  data=file.read_bytes();bundles.append({'file':file.name,'bytes':len(data),'gzip_bytes':len(zlib.compress(data,9))+12})
 assert not subprocess.check_output(['git','diff','458c9c6','--','frontend/package.json','frontend/package-lock.json','frontend/src/studio-v4-atlas.js','frontend/src/studio-v4-clinical-folio.js'])
 data={'sourceSha':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'routes':rows,'revisions_unchanged':True,'booking_consent_policy_preserved':True,'accepted_controller_files_unchanged':True,'no_dependency_manifest_change':True,'bundles':bundles,'originals':json.loads((ROOT/'audit-artifacts/premium-visual-pilots/artwork/renditions.json').read_text())}
 (out/'source-and-bundle-audit.json').write_text(json.dumps(data,indent=2),encoding='utf-8');print(f'{len(rows)} routes: published prose, metadata/schema, Atlas/Folio markup and directory destinations unchanged; revisions unchanged.')
if __name__=='__main__':main()
