"""Read-only clinical/SEO/accepted-scene parity and private asset boundary verification."""
from pathlib import Path
import hashlib,json,os,subprocess,sys,gzip

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
os.environ.pop('DATABASE_URL',None)
os.environ.update(DJANGO_SETTINGS_MODULE='tools.studio_v4_page_artwork_settings',AASTHA_STUDIO_V4='1',AASTHA_EDITORIAL_V37='1')
import django
django.setup()
from django.conf import settings
from django.test import Client,override_settings
from wagtail.models import Page,Revision
from bs4 import BeautifulSoup
from home.studio_v4_page_artwork import STUDIES,WIDTHS,AVIF_STUDIES


def main():
    out=ROOT/(sys.argv[1] if len(sys.argv)>1 else 'audit-artifacts/page-artwork-final-review');out.mkdir(parents=True,exist_ok=True);client=Client(HTTP_HOST='localhost')
    assert settings.DATABASES['default']['ENGINE']=='django.db.backends.sqlite3'
    assert 'page-artwork-studies'in str(settings.DATABASES['default']['NAME'])
    revisions=Revision.objects.count();rows=[]
    for page in Page.objects.live().public().order_by('path').specific():
        route=page.get_url()
        if not route or page.depth<2:continue
        with override_settings(STUDIO_V4_PAGE_ARTWORK_REVIEW=False):before=BeautifulSoup(client.get(route).content,'html.parser')
        response=client.get(route);after=BeautifulSoup(response.content,'html.parser');assert response.status_code==200,(route,response.status_code)
        for selector in ['title','h1','link[rel="canonical"]','meta[name="description"]','meta[property="og:image"]','article.st-prose','[data-v7-folio]','[data-v6-atlas]','.v4-pih-plate','#treatment-exhibition','[data-cinematic-collection]']:
            assert str(before.select_one(selector))==str(after.select_one(selector)),(route,selector)
        assert [s.get_text()for s in before.select('script[type="application/ld+json"]')]==[s.get_text()for s in after.select('script[type="application/ld+json"]')],route
        for selector in ['[data-v4-directory-entry] h3 a','.v4-reading-intro a','.st-reading-contents nav a']:
            assert [(a.get_text(' ',strip=True),a.get('href'))for a in before.select(selector)]==[(a.get_text(' ',strip=True),a.get('href'))for a in after.select(selector)],(route,selector)
        images=after.select('[data-page-artwork]')
        expected=[key for key,s in STUDIES.items()if s['route']==route and s.get('placement_enabled',True)]
        assert len(images)==len(expected),(route,len(images),expected)
        if route=='/blog/whiteheads/':assert not images
        rows.append({'route':route,'clinical_prose_metadata_schema_accepted_components_equal':True,'page_artwork':expected})
    assert Revision.objects.count()==revisions
    for key in STUDIES:
        original=client.get(f'/__page-artwork/{key}/original.png');assert original.status_code==200
        assert original['Content-Type']=='image/png' and original['X-Robots-Tag']=='noindex, nofollow'
        original_digest=hashlib.sha256(b''.join(original.streaming_content)).hexdigest();original.close()
        expected_original=Path(settings.STUDIO_V4_PAGE_ARTWORK_ROOT)/'originals'/STUDIES[key]['original']
        assert original_digest==hashlib.sha256(expected_original.read_bytes()).hexdigest()
        for width in WIDTHS:
            response=client.get(f'/__page-artwork/{key}-{width}.webp');assert response.status_code==200
            assert response['X-Robots-Tag']=='noindex, nofollow';response.close()
            if key in AVIF_STUDIES:
                response=client.get(f'/__page-artwork/{key}-{width}.avif');assert response.status_code==200
                assert response['Content-Type']=='image/avif' and response['X-Robots-Tag']=='noindex, nofollow';response.close()
        for override in [{'STUDIO_V4_PAGE_ARTWORK_REVIEW':False},{'STUDIO_V4_CINEMATIC_REVIEW':False}]:
            with override_settings(**override):
                assert client.get(f'/__page-artwork/{key}-640.webp').status_code==404
                assert client.get(f'/__page-artwork/{key}/original.png').status_code==404
        with override_settings(ALLOWED_HOSTS=['www.aasthaskincentre.in']):
            assert Client(HTTP_HOST='www.aasthaskincentre.in').get(f'/__page-artwork/{key}-640.webp?page-artwork=1').status_code==404
            assert Client(HTTP_HOST='www.aasthaskincentre.in').get(f'/__page-artwork/{key}/original.png?page-artwork=1').status_code==404
    booking=BeautifulSoup(client.get('/book-appointment/').content,'html.parser');text=booking.get_text(' ',strip=True)
    assert '₹500'in text and ('10 days'in text or 'ten days'in text) and booking.select_one('input[name="consent"][required]')
    protected=['frontend/package.json','frontend/package-lock.json','frontend/src/studio-v4-atlas.js','frontend/src/studio-v4-clinical-folio.js','frontend/src/studio-v4-directory.js','frontend/src/studio-v4-visual-pilots.js','home/templates/home/studio_v4/pih-plate.html']
    assert not subprocess.check_output(['git','diff','f3fe598','--',*protected])
    files=[* (ROOT/'home/static/ui/chunks').glob('studio-v4-page-artwork-*.js'),ROOT/'home/static/css/studio-v4-page-artwork.css']
    bundles=[{'file':f.relative_to(ROOT).as_posix(),'bytes':len(f.read_bytes()),'gzip_bytes':len(gzip.compress(f.read_bytes()))}for f in files]
    art=Path(settings.STUDIO_V4_PAGE_ARTWORK_ROOT);originals=json.loads((art/'renditions.json').read_text(encoding='utf-8'))
    for row in originals:assert hashlib.sha256((art/'originals'/row['original']).read_bytes()).hexdigest()==row['original_sha256']
    data={'sourceSha':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'routes':rows,'revisions_unchanged':True,'booking_consent_policy_preserved':True,'protected_source_files_unchanged':protected,'bundles':bundles,'originals':originals,'new_artworks':4,'new_dependencies':0,'public_media_boundary':'all four assets 404 with disabled flag or public host'}
    (out/'source-and-bundle-audit.json').write_text(json.dumps(data,indent=2),encoding='utf-8')
    print(f'{len(rows)} routes: published content/SEO/accepted scenes/P02 unchanged; 32 WebP/16 AVIF renditions and public/disabled boundaries verified.')


if __name__=='__main__':main()
