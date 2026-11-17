"""Read-only one-guide parity, closed Psoriasis status and protected-media integrity."""
from pathlib import Path
import hashlib,json,os,subprocess,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));sys.stdout.reconfigure(encoding='utf-8')
os.environ.pop('DATABASE_URL',None);os.environ.update(DJANGO_SETTINGS_MODULE='tools.studio_v4_co2_settings',AASTHA_EDITORIAL_V37='1',AASTHA_STUDIO_V4='1')
import django
django.setup()
from django.conf import settings
from django.test import Client,override_settings
from wagtail.models import Page,Revision
from bs4 import BeautifulSoup
OUT=ROOT/'audit-artifacts/fractional-co2-artwork-pilot-2026-11-17'
BASE='7b8703153102c7f15071b6d8ed64897acdecf925'


def main():
    assert settings.DATABASES['default']['ENGINE']=='django.db.backends.sqlite3' and 'page-artwork-studies' in str(settings.DATABASES['default']['NAME'])
    count=Revision.objects.count();client=Client(HTTP_HOST='localhost');route='/treatments/fractional-co2-laser/'
    page=Page.objects.live().get(slug='fractional-co2-laser');assert page.url==route
    with override_settings(STUDIO_V4_CO2_ARTWORK_REVIEW=False):before=BeautifulSoup(client.get(route).content,'html.parser')
    after=BeautifulSoup(client.get(route).content,'html.parser')
    selectors=['title','h1','.st-lede','.v4-reading-byline','.v4-read-start','article.st-prose','.st-reading-contents','.st-reviewer','link[rel="canonical"]','meta[name="description"]','meta[property="og:image"]']
    for sel in selectors:assert str(before.select_one(sel))==str(after.select_one(sel)),sel
    assert [s.get_text()for s in before.select('script[type="application/ld+json"]')]==[s.get_text()for s in after.select('script[type="application/ld+json"]')]
    assert not before.select('[data-page-artwork=co2]')and len(after.select('[data-page-artwork=co2]'))==1
    for flag in ['STUDIO_V4_CO2_ARTWORK_REVIEW','STUDIO_V4_PAGE_ARTWORK_REVIEW','STUDIO_V4_CINEMATIC_REVIEW']:
        with override_settings(**{flag:False}):
            for asset in ['original.png','800.avif','800.webp']:assert client.get('/__co2-artwork/'+asset+'?review=1').status_code==404
    with override_settings(ALLOWED_HOSTS=['www.aasthaskincentre.in']):
        public=Client(HTTP_HOST='www.aasthaskincentre.in')
        for asset in ['original.png','800.avif','800.webp']:assert public.get('/__co2-artwork/'+asset+'?review=1').status_code==404
        pso=BeautifulSoup(public.get('/treatments/psoriasis-treatment/').content,'html.parser')
        assert not pso.select('.v4-reading-cover img')and len(pso.select_one('article.st-prose').get_text())>1000
    assert not getattr(settings,'STUDIO_V4_PSORIASIS_ARTWORK_REVIEW',False)
    hashes=[]
    for doc,art in [
        ('docs/acne-like-eruptions-pilot/ASSET_HASHES.json',ROOT/'audit-artifacts/acne-like-eruptions-pilot-2026-11-17/artwork'),
        ('docs/eruptions-f1-f2-refinement/F2_HASHES.json',ROOT/'audit-artifacts/eruptions-f1-f2-refinement-2026-11-17/artwork'),
        ('docs/psoriasis-artwork-pilot/ASSET_HASHES.json',ROOT/'audit-artifacts/psoriasis-artwork-pilot-2026-11-17/artwork'),
        ('docs/psoriasis-g1-g2-comparison/ASSET_HASHES.json',ROOT/'audit-artifacts/psoriasis-g1-g2-comparison-2026-11-17/artwork'),
        ('docs/fractional-co2-artwork-pilot/ASSET_HASHES.json',OUT/'artwork')]:
        record=json.loads((ROOT/doc).read_text());assert hashlib.sha256((art/'originals'/record['original']).read_bytes()).hexdigest()==record['sha256']
        for row in record['renditions']:assert hashlib.sha256((art/'renditions'/row['file']).read_bytes()).hexdigest()==row['sha256']
        hashes.append({'original':record['original'],'sha256':record['sha256'],'renditions':len(record['renditions'])})
    response=client.get('/__co2-artwork/original.png');assert hashlib.sha256(b''.join(response.streaming_content)).hexdigest()==hashes[-1]['sha256'];response.close()
    for route2 in ['/blog/acne-like-eruptions/','/blog/cystic-acne/','/treatments/psoriasis-treatment/','/','/conditions/','/treatments/','/book-appointment/']:
        with override_settings(STUDIO_V4_CO2_ARTWORK_REVIEW=False):old=client.get(route2).content
        assert old==client.get(route2).content,route2
    protected=['home/static/css/studio-v4-page-artwork.css','home/static/css/studio-v4-psoriasis-artwork.css','home/static/css/studio-v4-eruptions-artwork.css','home/templates/home/studio_v4/reading.html','home/templates/home/studio_v4/page-artwork/study.html','frontend/src','frontend/package.json','frontend/package-lock.json','home/studio_v4_cystic_artwork.py','home/studio_v4_eruptions_artwork.py','home/studio_v4_psoriasis_artwork.py','docs/cystic-acne-pilot/PHOTOGRAPHY_HANDOFF.md','home/models.py']
    assert not subprocess.check_output(['git','diff',BASE,'--',*protected]);assert Revision.objects.count()==count
    result={'sourceSha':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'trackedDirty':bool(subprocess.check_output(['git','diff','--name-only']).strip()),'route':route,'wagtailPageId':page.id,'clinicalContentAuthorSeoSchemaIdentical':selectors,'privateDisabledPublicHostAndQueryGatesPass':True,'psoriasisPublicOpeningTypographyLed':True,'psoriasisOffInNewReview':True,'previousOriginalsAndRenditionsUnchanged':hashes,'wagtailRevisionsUnchanged':True,'acceptedOtherRoutesUnchangedWithH1Flag':True,'protectedFilesUnchanged':protected,'newLibraries':0}
    (OUT/'source-review.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print('PASS: published CO2 route/content/SEO/schema; public Psoriasis typography, archived masters/derivatives, all private gates, accepted routes and Wagtail revisions preserved.')


if __name__=='__main__':main()
