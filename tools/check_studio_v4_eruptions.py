"""Read-only one-article parity and selected Cystic file preservation; no Cystic performance rerun."""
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

OUT=ROOT/'audit-artifacts/acne-like-eruptions-pilot-2026-11-17'


def main():
    assert settings.DATABASES['default']['ENGINE']=='django.db.backends.sqlite3'and'page-artwork-studies'in str(settings.DATABASES['default']['NAME'])
    count=Revision.objects.count();client=Client(HTTP_HOST='localhost');route='/blog/acne-like-eruptions/'
    with override_settings(STUDIO_V4_ERUPTIONS_ARTWORK_REVIEW=False):before=BeautifulSoup(client.get(route).content,'html.parser')
    after=BeautifulSoup(client.get(route).content,'html.parser')
    for sel in ['title','h1','.st-lede','.v4-reading-byline','.v4-read-start','article.st-prose','.st-reading-contents','link[rel="canonical"]','meta[name="description"]','meta[property="og:image"]']:
        assert str(before.select_one(sel))==str(after.select_one(sel)),sel
    assert [s.get_text()for s in before.select('script[type="application/ld+json"]')]==[s.get_text()for s in after.select('script[type="application/ld+json"]')]
    assert not before.select('[data-page-artwork=eruptions]')and len(after.select('[data-page-artwork=eruptions]'))==1
    hashes=[]
    for record,root in [('docs/cystic-acne-pilot/ASSET_HASHES.json','audit-artifacts/cystic-acne-pilot-2026-11-17/artwork'),('docs/cystic-final-comparison/E2_HASHES.json','audit-artifacts/cystic-final-comparison-2026-11-17/artwork'),('docs/acne-like-eruptions-pilot/ASSET_HASHES.json','audit-artifacts/acne-like-eruptions-pilot-2026-11-17/artwork')]:
        data=json.loads((ROOT/record).read_text());art=ROOT/root;assert hashlib.sha256((art/'originals'/data['original']).read_bytes()).hexdigest()==data['sha256']
        for image in data['renditions']:assert hashlib.sha256((art/'renditions'/image['file']).read_bytes()).hexdigest()==image['sha256']
        hashes.append({'original':data['original'],'sha256':data['sha256'],'renditions':len(data['renditions'])})
    native=Path('C:/Users/GIGABYTE/.codex/generated_images/01a1c57a-b934-7823-930f-7de7221db6b9/exec-4dfa6563-d210-4a89-bc65-715ee881fd69.png')
    assert native.read_bytes()==(OUT/'artwork/originals/F1-similar-form-different-material.png').read_bytes()
    for name in ['original.png','800.avif','800.webp','1536.avif']:
        response=client.get('/__eruptions-artwork/'+name);assert response.status_code==200 and response['X-Robots-Tag']=='noindex, nofollow';response.close()
        with override_settings(STUDIO_V4_ERUPTIONS_ARTWORK_REVIEW=False):assert client.get('/__eruptions-artwork/'+name+'?eruptions-artwork=1').status_code==404
        with override_settings(ALLOWED_HOSTS=['www.aasthaskincentre.in']):assert Client(HTTP_HOST='www.aasthaskincentre.in').get('/__eruptions-artwork/'+name+'?eruptions-artwork=1').status_code==404
    protected=['home/studio_v4_cystic_artwork.py','home/static/css/studio-v4-page-artwork.css','home/templates/home/studio_v4/page-artwork/study.html','docs/cystic-acne-pilot/PHOTOGRAPHY_HANDOFF.md','frontend/package.json','frontend/package-lock.json','frontend/src/studio-v4-page-artwork.js','frontend/src/studio-v4-atlas.js','frontend/src/studio-v4-clinical-folio.js','home/templates/home/studio_v4/reading.html','home/models.py','home/approved_media.py']
    assert not subprocess.check_output(['git','diff','f9461a8','--',*protected])
    assert settings.STUDIO_V4_CYSTIC_CANDIDATE=='E2'and settings.STUDIO_V4_CYSTIC_LAYOUT=='B'
    assert Revision.objects.count()==count
    (OUT/'source-review.json').write_text(json.dumps({'sourceSha':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'article':route,'publishedContentSeoSchemaGuideLinksEqual':True,'nativeAndRenditionHashes':hashes,'nativeF1CopyUnchanged':True,'privateAndDefaultOffGatesPassed':True,'wagtailRevisionsUnchanged':True,'selectedCysticPrivateProfile':'E2/B inherited unchanged; not performance-retested','protectedSourceFilesUnchanged':protected,'newLibraries':0},indent=2),encoding='utf-8')
    print('New article content/SEO/schema/guide links unchanged; F1 gates/native hashes pass; Cystic E1/E2 files and selected B runtime preserved without performance retesting.')


if __name__=='__main__':main()
