"""One-article parity, preserved E1 and comparison media gates; no sitewide audits."""
from pathlib import Path
import hashlib,json,os,subprocess,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));sys.stdout.reconfigure(encoding='utf-8')
os.environ.pop('DATABASE_URL',None);os.environ.update(DJANGO_SETTINGS_MODULE='tools.studio_v4_cystic_settings',AASTHA_EDITORIAL_V37='1',AASTHA_STUDIO_V4='1')
import django
django.setup()
from django.conf import settings
from django.test import Client,override_settings
from bs4 import BeautifulSoup
from wagtail.models import Revision

OUT=ROOT/'audit-artifacts/cystic-final-comparison-2026-11-17'


def main():
    assert settings.DATABASES['default']['ENGINE']=='django.db.backends.sqlite3'and'page-artwork-studies'in str(settings.DATABASES['default']['NAME'])
    rev=Revision.objects.count();client=Client(HTTP_HOST='localhost');route='/blog/cystic-acne/'
    before=BeautifulSoup(client.get(route).content,'html.parser');rows=[]
    for layout in ['A','B']:
        with override_settings(STUDIO_V4_CYSTIC_CANDIDATE='E2',STUDIO_V4_CYSTIC_LAYOUT=layout,STUDIO_V4_CYSTIC_ARTWORK_ROOT=OUT/'artwork'):
            after=BeautifulSoup(client.get(route).content,'html.parser')
            for sel in ['title','h1','.st-lede','.v4-reading-byline','.v4-read-start','article.st-prose','link[rel="canonical"]','meta[name="description"]','meta[property="og:image"]','.st-reading-contents']:
                assert str(before.select_one(sel))==str(after.select_one(sel)),(layout,sel)
            assert [e.get_text()for e in before.select('script[type="application/ld+json"]')]==[e.get_text()for e in after.select('script[type="application/ld+json"]')]
            image=client.get('/__cystic-artwork/original.png');digest=hashlib.sha256(b''.join(image.streaming_content)).hexdigest();image.close()
            assert digest=='c4b8e48a25ebf60aa65f9b9b55670b420e725f32f22f9cd3af14e1c218bac16a'
            with override_settings(STUDIO_V4_CYSTIC_ARTWORK_REVIEW=False):assert client.get('/__cystic-artwork/800.avif?candidate=E2&layout=B').status_code==404
            with override_settings(ALLOWED_HOSTS=['www.aasthaskincentre.in']):assert Client(HTTP_HOST='www.aasthaskincentre.in').get('/__cystic-artwork/800.avif?candidate=E2&layout=B').status_code==404
            rows.append({'layout':layout,'article_content_metadata_schema_guide_destinations_equal':True,'served_native_sha256':digest})
    e1=json.loads((ROOT/'docs/cystic-acne-pilot/ASSET_HASHES.json').read_text());e2=json.loads((ROOT/'docs/cystic-final-comparison/E2_HASHES.json').read_text())
    for record,art in [(e1,ROOT/'audit-artifacts/cystic-acne-pilot-2026-11-17/artwork'),(e1,OUT/'artwork/E1'),(e2,OUT/'artwork')]:
        assert hashlib.sha256((art/'originals'/record['original']).read_bytes()).hexdigest()==record['sha256']
        for row in record['renditions']:assert hashlib.sha256((art/'renditions'/row['file']).read_bytes()).hexdigest()==row['sha256']
    native=Path('C:/Users/GIGABYTE/.codex/generated_images/01a1c57a-b934-7823-930f-7de7221db6b9/exec-dbaa385f-1100-4a50-b346-79b71b95902e.png')
    assert native.read_bytes()==(OUT/'artwork/originals/E2-the-narrow-bearing.png').read_bytes()
    protected=['docs/cystic-acne-pilot/PHOTOGRAPHY_HANDOFF.md','frontend/package.json','frontend/package-lock.json','frontend/src/studio-v4-page-artwork.js','frontend/src/studio-v4-atlas.js','frontend/src/studio-v4-clinical-folio.js','home/templates/home/studio_v4/reading.html','home/templates/home/studio_v4/location.html','home/models.py']
    assert not subprocess.check_output(['git','diff','58dd132','--',*protected])
    assert Revision.objects.count()==rev
    (OUT/'focused-source.json').write_text(json.dumps({'sourceSha':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'article':route,'layouts':rows,'E1_native_and_all_derivatives_preserved':True,'E1_reference_copy_byte_identical':True,'E2_native_copy_byte_identical':True,'E2_renditions':len(e2['renditions']),'defaultOffAndPublicHostGates':True,'wagtailRevisionsUnchanged':True,'protectedSourcesUnchanged':protected,'newLibraries':0},indent=2),encoding='utf-8')
    print('One article: E1/E2 A/B clinical content,metadata,schema and guide links match; E1 preserved; native/derivative hashes and private gates pass.')


if __name__=='__main__':main()
