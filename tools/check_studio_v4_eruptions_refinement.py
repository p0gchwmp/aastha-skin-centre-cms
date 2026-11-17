"""One-route image-version parity and immutable F1/F2 proof; no accepted sitewide re-audit."""
from pathlib import Path
import hashlib,json,os,subprocess,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));sys.stdout.reconfigure(encoding='utf-8')
os.environ.pop('DATABASE_URL',None);os.environ.update(DJANGO_SETTINGS_MODULE='tools.studio_v4_eruptions_settings',AASTHA_EDITORIAL_V37='1',AASTHA_STUDIO_V4='1')
import django
django.setup()
from django.conf import settings
from django.test import Client,override_settings
from wagtail.models import Revision
from bs4 import BeautifulSoup
OUT=ROOT/'audit-artifacts/eruptions-f1-f2-refinement-2026-11-17'


def main():
    assert settings.DATABASES['default']['ENGINE']=='django.db.backends.sqlite3'and'page-artwork-studies'in str(settings.DATABASES['default']['NAME'])
    count=Revision.objects.count();client=Client(HTTP_HOST='localhost');route='/blog/acne-like-eruptions/'
    before=BeautifulSoup(client.get(route).content,'html.parser')
    with override_settings(STUDIO_V4_ERUPTIONS_CANDIDATE='F2',STUDIO_V4_ERUPTIONS_ARTWORK_ROOT=OUT/'artwork'):
        after=BeautifulSoup(client.get(route).content,'html.parser')
        for selector in ['main','title','h1','link[rel="canonical"]','meta[name="description"]','meta[property="og:image"]']:
            assert str(before.select_one(selector))==str(after.select_one(selector)),selector
        assert [s.get_text()for s in before.select('script[type="application/ld+json"]')]==[s.get_text()for s in after.select('script[type="application/ld+json"]')]
        response=client.get('/__eruptions-artwork/original.png');digest=hashlib.sha256(b''.join(response.streaming_content)).hexdigest();response.close();assert digest=='818e67f98e79a945781a6fbdb4af9149a5c0b0692ce41872e82d551b9b9bab9e'
        with override_settings(STUDIO_V4_ERUPTIONS_ARTWORK_REVIEW=False):assert client.get('/__eruptions-artwork/800.avif?candidate=F2').status_code==404
        with override_settings(ALLOWED_HOSTS=['www.aasthaskincentre.in']):assert Client(HTTP_HOST='www.aasthaskincentre.in').get('/__eruptions-artwork/800.avif?candidate=F2').status_code==404
    hashes=[]
    f1=json.loads((ROOT/'docs/acne-like-eruptions-pilot/ASSET_HASHES.json').read_text());f2=json.loads((ROOT/'docs/eruptions-f1-f2-refinement/F2_HASHES.json').read_text())
    for record,art in [(f1,ROOT/'audit-artifacts/acne-like-eruptions-pilot-2026-11-17/artwork'),(f1,OUT/'artwork/F1'),(f2,OUT/'artwork')]:
        assert hashlib.sha256((art/'originals'/record['original']).read_bytes()).hexdigest()==record['sha256']
        for row in record['renditions']:assert hashlib.sha256((art/'renditions'/row['file']).read_bytes()).hexdigest()==row['sha256']
        hashes.append({'original':record['original'],'sha256':record['sha256'],'renditions':len(record['renditions'])})
    output=Path('C:/Users/GIGABYTE/.codex/generated_images/01a1c57a-b934-7823-930f-7de7221db6b9/exec-331eae42-fb0b-4b46-90c9-6fb5b818b0aa.png');assert output.read_bytes()==(OUT/'artwork/originals/F2-refined-composition.png').read_bytes()
    protected=['home/static/css/studio-v4-eruptions-artwork.css','home/static/css/studio-v4-page-artwork.css','home/templates/home/studio_v4/reading.html','home/templates/home/studio_v4/page-artwork/study.html','home/templates/home/studio_v4/assets.html','frontend/src/studio-v4-page-artwork.js','frontend/src/studio-v4-atlas.js','frontend/src/studio-v4-clinical-folio.js','frontend/package.json','frontend/package-lock.json','home/studio_v4_cystic_artwork.py','docs/cystic-acne-pilot/PHOTOGRAPHY_HANDOFF.md','home/models.py']
    assert not subprocess.check_output(['git','diff','f590e41','--',*protected]);assert Revision.objects.count()==count
    (OUT/'source-review.json').write_text(json.dumps({'sourceSha':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'route':route,'mainHtmlClinicalContentSeoSchemaIdentical':True,'privatePublicHostAndDisabledGatesPass':True,'F1MasterAndRenditionsUnchanged':True,'F1CopyByteIdentical':True,'F2NativeOutputCopyUnchanged':True,'hashes':hashes,'wagtailRevisionsUnchanged':True,'layoutControlsCysticAndProtectedFilesUnchanged':protected,'newLibraries':0,'automaticSelection':False},indent=2),encoding='utf-8')
    print('F1/F2 page HTML,clinical content,SEO/schema match exactly; F1 preserved; F2 native/hash and private-gate checks pass. No layout/Cystic changes.')


if __name__=='__main__':main()
