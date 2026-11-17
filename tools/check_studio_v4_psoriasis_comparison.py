"""Read-only G1/G2 parity, immutable masters and settings-only private asset boundaries."""
from pathlib import Path
import hashlib,json,os,subprocess,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));sys.stdout.reconfigure(encoding='utf-8')
os.environ.pop('DATABASE_URL',None);os.environ.update(DJANGO_SETTINGS_MODULE='tools.studio_v4_psoriasis_settings',AASTHA_EDITORIAL_V37='1',AASTHA_STUDIO_V4='1')
import django
django.setup()
from django.conf import settings
from django.test import Client,override_settings
from wagtail.models import Page,Revision
from bs4 import BeautifulSoup
OUT=ROOT/'audit-artifacts/psoriasis-g1-g2-comparison-2026-11-17'
BASE='ee1a941a3f08091d1d29d09647f8289346ac6384'


def main():
    assert settings.DATABASES['default']['ENGINE']=='django.db.backends.sqlite3' and 'page-artwork-studies' in str(settings.DATABASES['default']['NAME'])
    count=Revision.objects.count();client=Client(HTTP_HOST='localhost');route='/treatments/psoriasis-treatment/'
    page=Page.objects.live().get(slug='psoriasis-treatment');assert page.url==route
    before=BeautifulSoup(client.get(route).content,'html.parser');assert before.select_one('.v10-art-imprint cite').get_text()=='Intervals in Blue'
    selectors=['title','h1','.st-lede','.v4-reading-byline','.v4-read-start','article.st-prose','.st-reading-contents','.st-reviewer','link[rel="canonical"]','meta[name="description"]','meta[property="og:image"]']
    with override_settings(STUDIO_V4_PSORIASIS_CANDIDATE='G2',STUDIO_V4_PSORIASIS_ARTWORK_ROOT=OUT/'artwork'):
        after=BeautifulSoup(client.get(route).content,'html.parser');assert after.select_one('.v10-art-imprint cite').get_text()=='The Space Between'
        for sel in selectors:assert str(before.select_one(sel))==str(after.select_one(sel)),sel
        assert [s.get_text()for s in before.select('script[type="application/ld+json"]')]==[s.get_text()for s in after.select('script[type="application/ld+json"]')]
        for soup in [before,after]:soup.select_one('[data-page-artwork=psoriasis]').replace_with('Artwork-only difference')
        assert str(before.select_one('main'))==str(after.select_one('main'))
        response=client.get('/__psoriasis-artwork/original.png');assert hashlib.sha256(b''.join(response.streaming_content)).hexdigest()=='0794b51b51754f7c5e90c2a772bfb814c210da83fb112ef9d756a3aefe1cc6d3';response.close()
        for flag in ['STUDIO_V4_PSORIASIS_ARTWORK_REVIEW','STUDIO_V4_PAGE_ARTWORK_REVIEW','STUDIO_V4_CINEMATIC_REVIEW']:
            with override_settings(**{flag:False}):
                for asset in ['original.png','800.avif','800.webp']:assert client.get('/__psoriasis-artwork/'+asset+'?candidate=G2').status_code==404
        with override_settings(ALLOWED_HOSTS=['www.aasthaskincentre.in']):
            for asset in ['original.png','800.avif','800.webp']:assert Client(HTTP_HOST='www.aasthaskincentre.in').get('/__psoriasis-artwork/'+asset+'?candidate=G2').status_code==404
        for asset in ['799.avif','800.jpg']:assert client.get('/__psoriasis-artwork/'+asset).status_code==404
    hashes=[]
    for recordpath,art in [
        ('docs/acne-like-eruptions-pilot/ASSET_HASHES.json',ROOT/'audit-artifacts/acne-like-eruptions-pilot-2026-11-17/artwork'),
        ('docs/eruptions-f1-f2-refinement/F2_HASHES.json',ROOT/'audit-artifacts/eruptions-f1-f2-refinement-2026-11-17/artwork'),
        ('docs/psoriasis-artwork-pilot/ASSET_HASHES.json',ROOT/'audit-artifacts/psoriasis-artwork-pilot-2026-11-17/artwork'),
        ('docs/psoriasis-artwork-pilot/ASSET_HASHES.json',OUT/'artwork/G1'),
        ('docs/psoriasis-g1-g2-comparison/ASSET_HASHES.json',OUT/'artwork')]:
        record=json.loads((ROOT/recordpath).read_text());assert hashlib.sha256((art/'originals'/record['original']).read_bytes()).hexdigest()==record['sha256']
        for row in record['renditions']:assert hashlib.sha256((art/'renditions'/row['file']).read_bytes()).hexdigest()==row['sha256']
        hashes.append({'original':record['original'],'sha256':record['sha256'],'renditions':len(record['renditions'])})
    output=Path('C:/Users/GIGABYTE/.codex/generated_images/01a1c57a-b934-7823-930f-7de7221db6b9/exec-65d7af97-73de-49dc-859b-1f3dd24851b3.png');assert output.read_bytes()==(OUT/'artwork/originals/G2-the-space-between.png').read_bytes()
    protected=['home/static/css','home/templates','frontend/src','frontend/package.json','frontend/package-lock.json','home/studio_v4_cystic_artwork.py','home/studio_v4_eruptions_artwork.py','docs/cystic-acne-pilot/PHOTOGRAPHY_HANDOFF.md','home/models.py']
    assert not subprocess.check_output(['git','diff',BASE,'--',*protected]);assert Revision.objects.count()==count
    result={'sourceSha':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'trackedDirty':bool(subprocess.check_output(['git','diff','--name-only']).strip()),'route':route,'wagtailPageId':page.id,'clinicalContentAuthorSeoSchemaIdentical':selectors,'mainHtmlIdenticalOutsideArtworkFigure':True,'privateDisabledPublicHostAndQueryGatesPass':True,'G1DefaultPreserved':True,'F1F2G1OriginalsAndRenditionsUnchanged':True,'G1PortableCopyByteIdentical':True,'G2MasterMatchesProviderOutput':True,'hashes':hashes,'wagtailRevisionsUnchanged':True,'protectedFilesUnchanged':protected,'newLibraries':0}
    (OUT/'source-review.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print('PASS: G1/G2 content/SEO/schema and all HTML outside artwork identical; original G1 and F1/F2 preserved; G2 native integrity and all private gates pass.')


if __name__=='__main__':main()
