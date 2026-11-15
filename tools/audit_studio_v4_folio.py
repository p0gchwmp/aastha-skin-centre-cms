"""Read-only source/metadata parity and deterministic bundle measurements on local fixtures."""
from pathlib import Path
import hashlib
import json
import os
import subprocess
import sys
import zlib

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.pop('DATABASE_URL', None)
os.environ['DJANGO_SETTINGS_MODULE'] = 'tools.studio_v4_folio_settings'
os.environ['AASTHA_STUDIO_V4'] = '1'
os.environ['AASTHA_EDITORIAL_V37'] = '1'
import django
django.setup()
from bs4 import BeautifulSoup
from django.conf import settings
from django.test import Client, override_settings
from wagtail.models import Revision
from home.models import TreatmentPage


def digest(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def main():
    if settings.DATABASES['default']['ENGINE'] != 'django.db.backends.sqlite3':
        raise RuntimeError('Only an isolated SQLite fixture is permitted.')
    out = ROOT / (sys.argv[1] if len(sys.argv) > 1 else 'audit-artifacts/folio-creative-correction')
    out.mkdir(parents=True, exist_ok=True)
    client = Client(HTTP_HOST='localhost')
    revision_count = Revision.objects.count()
    rows = []
    for page in TreatmentPage.objects.live().public().order_by('path'):
        url = page.get_url()
        with override_settings(STUDIO_V4_FOLIO_REVIEW=False):
            before = BeautifulSoup(client.get(url).content, 'html.parser')
        after = BeautifulSoup(client.get(url).content, 'html.parser')
        a, b = before.select_one('article.st-prose'), after.select_one('article.st-prose')
        assert a is not None and b is not None, url
        assert a.decode_contents() == b.decode_contents(), url
        for selector in ('title', 'link[rel="canonical"]', 'meta[name="description"]'):
            assert str(before.select_one(selector)) == str(after.select_one(selector)), (url, selector)
        assert [s.get_text() for s in before.select('script[type="application/ld+json"]')] == [s.get_text() for s in after.select('script[type="application/ld+json"]')], url
        folio = after.select_one('[data-v7-folio]')
        if folio:
            assert len(after.select('[data-v3-reading-points]')) == 1
            assert not after.select('[data-v4-visit-leaf]')
            assert not folio.select('details, summary')
            assert not folio.select('.v7-folio-source, .v7-folio-intro')
            assert not after.select('.v5-chapter-strip')
            assert not after.select_one('#reading-contents > details').has_attr('open')
            assert len(after.select('h1')) == 1
            assert not folio.select('script')
            assert page.introduction not in folio.get_text(' ', strip=True)
            for link in folio.select('.v7-reading-point a'):
                assert b.find(id=link['href'][1:]), url
        rows.append({'path': url, 'folio': bool(folio), 'theme': folio.get('data-folio-theme') if folio else None, 'clinical_article_sha256': digest(b.decode_contents()), 'metadata_and_schema_equal': True})
    assert Revision.objects.count() == revision_count
    booking = BeautifulSoup(client.get('/book-appointment/').content, 'html.parser')
    text = booking.get_text(' ', strip=True)
    assert '₹500' in text and ('10 days' in text or 'ten days' in text)
    assert booking.select_one('input[name="consent"][required]')
    bundles = []
    for pattern in ('studio-v4-clinical-folio-*.js', 'gsap-*.js', 'studio-v4-visit-leaf-*.js'):
        for file in (ROOT / 'home/static/ui/chunks').glob(pattern):
            data = file.read_bytes()
            bundles.append({'file': file.name, 'bytes': len(data), 'gzip_bytes': len(zlib.compress(data, 9)) - 6 + 18})
    css = ROOT / 'home/static/css/studio-v4-clinical-folio.css'
    bundles.append({'file': css.name, 'bytes': css.stat().st_size, 'gzip_bytes': len(zlib.compress(css.read_bytes(), 9)) - 6 + 18})
    package = json.loads((ROOT / 'frontend/package.json').read_text(encoding='utf-8'))
    report = {'sourceSha': subprocess.check_output(['git', '-C', str(ROOT), 'rev-parse', 'HEAD'], text=True).strip(), 'routes': rows, 'revision_count_unchanged': True,
              'consultation_and_consent_preserved': True, 'bundles': bundles, 'existing_dependencies': {key: package['dependencies'][key] for key in ('gsap', 'motion')},
              'dependency_manifest_changed': bool(subprocess.check_output(['git', '-C', str(ROOT), 'diff', 'f63ba12', '--', 'frontend/package.json', 'frontend/package-lock.json']))}
    assert not report['dependency_manifest_changed']
    (out / 'source-and-bundle-audit.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    print(f"{len(rows)} treatment routes: unchanged clinical prose, metadata and schema; {sum(row['folio'] for row in rows)} eligible folios; revisions unchanged.")


if __name__ == '__main__':
    main()
