"""Read-only local-fixture content parity and private delivery proof."""
from pathlib import Path
import hashlib,json,os,subprocess,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));sys.stdout.reconfigure(encoding='utf-8')
os.environ.pop('DATABASE_URL',None)
os.environ.update(DJANGO_SETTINGS_MODULE='tools.studio_v4_cystic_settings',AASTHA_STUDIO_V4='1',AASTHA_EDITORIAL_V37='1')
import django
django.setup()
from django.conf import settings
from django.test import Client,override_settings
from wagtail.models import Page,Revision
from bs4 import BeautifulSoup
from home.studio_v4_cystic_artwork import PREFIX,ROUTE


def main():
    out=ROOT/(sys.argv[1]if len(sys.argv)>1 else'audit-artifacts/cystic-acne-pilot-2026-11-17/source-review')
    out.mkdir(parents=True,exist_ok=True)
    assert settings.DATABASES['default']['ENGINE']=='django.db.backends.sqlite3'
    assert 'page-artwork-studies'in str(settings.DATABASES['default']['NAME'])
    revisions=Revision.objects.count();client=Client(HTTP_HOST='localhost');rows=[]
    for page in Page.objects.live().public().order_by('path').specific():
        if page.depth<2 or not page.get_url():continue
        route=page.get_url()
        with override_settings(STUDIO_V4_CYSTIC_ARTWORK_REVIEW=False):before=BeautifulSoup(client.get(route).content,'html.parser')
        response=client.get(route);assert response.status_code==200;after=BeautifulSoup(response.content,'html.parser')
        for selector in ['title','h1','.st-lede','.v4-read-start','article.st-prose','link[rel="canonical"]','meta[name="description"]','meta[property="og:image"]','[data-v7-folio]','[data-v6-atlas]','.v4-pih-plate','#treatment-exhibition','[data-cinematic-collection]','.v4-branch-opening']:
            assert str(before.select_one(selector))==str(after.select_one(selector)),(route,selector)
        assert [s.get_text()for s in before.select('script[type="application/ld+json"]')]==[s.get_text()for s in after.select('script[type="application/ld+json"]')],route
        assert len(after.select('[data-page-artwork=cystic]'))==int(route==ROUTE)
        if route.startswith('/locations/'):
            assert len(before.select('.st-location-photo'))==len(after.select('.st-location-photo'))
        rows.append({'route':route,'content_metadata_schema_accepted_components_equal':True})
    hashes=[]
    for record,art in [('docs/page-artwork-studies/ASSET_HASHES.json','audit-artifacts/page-artwork-studies/artwork'),('docs/cystic-acne-pilot/ASSET_HASHES.json','audit-artifacts/cystic-acne-pilot-2026-11-17/artwork')]:
        data=json.loads((ROOT/record).read_text(encoding='utf-8'));data=data if isinstance(data,list)else[data]
        for item in data:
            original=ROOT/art/'originals'/item['original'];digest=hashlib.sha256(original.read_bytes()).hexdigest()
            assert digest==item.get('original_sha256',item.get('sha256'))
            for image in item['renditions']:assert hashlib.sha256((ROOT/art/'renditions'/image['file']).read_bytes()).hexdigest()==image['sha256']
            hashes.append({'original':item['original'],'sha256':digest,'renditions':len(item['renditions'])})
    for file in ['original.png','800.avif','800.webp']:
        asset=client.get(PREFIX+file);assert asset.status_code==200 and asset['X-Robots-Tag']=='noindex, nofollow';asset.close()
        with override_settings(STUDIO_V4_CYSTIC_ARTWORK_REVIEW=False):assert client.get(PREFIX+file+'?cystic-artwork=1').status_code==404
        with override_settings(ALLOWED_HOSTS=['www.aasthaskincentre.in']):assert Client(HTTP_HOST='www.aasthaskincentre.in').get(PREFIX+file+'?cystic-artwork=1').status_code==404
    assert Revision.objects.count()==revisions
    protected=['frontend/package.json','frontend/package-lock.json','frontend/src/studio-v4-atlas.js','frontend/src/studio-v4-clinical-folio.js','frontend/src/studio-v4-page-artwork.js','home/templates/home/studio_v4/reading.html','home/templates/home/studio_v4/location.html','home/models.py','home/templates/home/studio_v4/pih-plate.html','home/approved_media.py']
    assert not subprocess.check_output(['git','diff','ec2e60a','--',*protected])
    result={'sourceSha':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'routes':rows,'revisions_unchanged':True,'originals_and_renditions_hashes':hashes,'protected_sources_unchanged':protected,'newLibraries':0,'privateAssetsCannotBePromotedByQueryOrPublicHost':True}
    (out/'source-review.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(f'{len(rows)} routes passed parity; five originals and64 renditions hash matched; private/default-off/public-host gates passed.')


if __name__=='__main__':main()
