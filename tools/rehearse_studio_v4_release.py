"""Offline-only consolidation checks; never reads a hosted database.

Run actions in separate processes. Export is restricted to the existing sanitized
SQLite fixture; all other actions require the dedicated loopback stage database.
No initialize_cms, sync_public_clinic_facts, build, deployment or message sending.
"""
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'audit-artifacts/release-consolidation-2026-11-18'
sys.path.insert(0, str(ROOT))
ACTION = sys.argv[1]
os.environ['DJANGO_SETTINGS_MODULE'] = (
    'tools.studio_v4_selected_articles_settings' if ACTION == 'export'
    else 'tools.studio_v4_staging_settings'
)
import django
django.setup()
from django.apps import apps
from django.conf import settings
from django.core import serializers
from django.core.management import call_command
from django.core.serializers.json import DjangoJSONEncoder
from django.db import connection

class FullPrecisionEncoder(DjangoJSONEncoder):
    def default(self, value):
        if isinstance(value, datetime):
            return value.isoformat(timespec='microseconds')
        return super().default(value)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, default=str).encode()).hexdigest()


def save(name, value):
    (OUT / name).write_text(json.dumps(value, indent=2, default=str), encoding='utf-8')


def check_target():
    db = settings.DATABASES['default']
    assert db['ENGINE'].endswith('postgresql')
    assert db['HOST'] == '127.0.0.1' and str(db['PORT']) == '56518'
    assert db['NAME'] == 'aastha_studio_v4_stage'
    assert Path(settings.MEDIA_ROOT).resolve().is_relative_to(OUT.resolve())


def models():
    # Public fixture data only. No users, sessions, submissions, documents,
    # logs, tokens, private attachments or search-index internals are exported.
    allowed = {'auth.group', 'wagtailcore.page', 'wagtailcore.site',
               'wagtailcore.locale', 'wagtailcore.collection', 'wagtailcore.revision',
               'wagtailcore.workflow', 'wagtailcore.workflowtask', 'wagtailcore.task',
               'wagtailcore.groupapprovaltask', 'wagtailcore.workflowpage',
               'wagtailimages.image', 'wagtailimages.rendition'}
    return [m for m in apps.get_models() if m._meta.app_label in {'home', 'seo_support'}
            or m._meta.label_lower in allowed]


def fingerprint():
    data = {}
    for model in models():
        if model._meta.label_lower == 'wagtailimages.rendition':
            continue  # Derived cache can legitimately be generated during rendering.
        rows = list(model.objects.order_by('pk').values())
        from django.contrib.contenttypes.models import ContentType
        for field in model._meta.fields:
            if field.is_relation and field.related_model is ContentType:
                for row in rows:
                    if row.get(field.attname):
                        row[field.attname] = ContentType.objects.get(pk=row[field.attname]).natural_key()
        # psycopg and SQLite use different textual UTC-offset forms. Compare
        # instants at full microsecond precision, not driver string formatting.
        for row in rows:
            for key,value in row.items():
                if isinstance(value,datetime):
                    assert value.tzinfo is not None
                    row[key] = value.astimezone(timezone.utc).isoformat(timespec='microseconds')
        data[model._meta.label_lower] = rows
    return {'sha256': digest(data), 'counts': {k: len(v) for k,v in data.items()},
            'modelHashes': {k:digest(v) for k,v in data.items()},
            'fieldHashes': {k:{f:digest([r[f] for r in v]) for f in v[0]} for k,v in data.items() if v}}


if ACTION == 'export':
    assert settings.DATABASES['default']['ENGINE'].endswith('sqlite3')
    assert Path(settings.DATABASES['default']['NAME']).resolve() == (ROOT / 'audit-artifacts/page-artwork-studies/review.sqlite3').resolve()
    from django.contrib.auth import get_user_model
    from wagtail.models import Page
    assert get_user_model().objects.count() == 0
    assert Page.objects.exclude(depth=1).exclude(live=True).count() == 0
    ordered = serializers.sort_dependencies([(m._meta.app_config,[m]) for m in models()],allow_cycles=True)
    objects = [o for m in ordered for o in m.objects.order_by('pk')]
    with (OUT / 'sanitized-fixture-v4.json').open('w', encoding='utf-8') as stream:
        serializers.serialize('json', objects, stream=stream, use_natural_foreign_keys=True, cls=FullPrecisionEncoder)
    media_source = Path(settings.MEDIA_ROOT).resolve()
    media_target = OUT / 'stage/media'
    manifest = {}
    for label in ['wagtailimages.Image', 'wagtailimages.Rendition']:
        for obj in apps.get_model(label).objects.all():
            relative = obj.file.name
            source = (media_source / relative).resolve()
            assert source.is_relative_to(media_source) and source.is_file()
            if label.endswith('.Image'):
                assert relative == 'original_images/dr-cheena-langer-approved.webp'
            target = media_target / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            if target.exists():
                assert target.read_bytes() == source.read_bytes()
            else:
                shutil.copy2(source, target)
            manifest[relative] = hashlib.sha256(source.read_bytes()).hexdigest()
    save('sanitized-source-v4.json', {'fingerprint': fingerprint(), 'media': manifest,
        'users': 0, 'fixtureSha256': hashlib.sha256((OUT/'sanitized-fixture-v4.json').read_bytes()).hexdigest(),
        'sourceDatabase': 'Existing sanitized local SQLite fixture; not production'})
    print('Exported public sanitized fixture and approved portrait only.')
else:
    check_target()
    if ACTION == 'load':
        from wagtail.models import Page
        assert Page.objects.count() <= 2 or (OUT/'restored-fingerprint.json').exists(), 'Only this owned rehearsal database may be loaded'
        call_command('loaddata', str(OUT / 'sanitized-fixture-v4.json'), verbosity=0)
        source = json.loads((OUT/'sanitized-source-v4.json').read_text())
        actual = fingerprint()
        save('postgres-loaded.json', actual)
        assert actual == source['fingerprint'], 'Content transfer mismatch'
        print('PostgreSQL fixture matches source content and revisions exactly.')
    elif ACTION == 'probe':
        from bs4 import BeautifulSoup
        from django.test import Client, override_settings
        from wagtail.models import Page
        from home.models import SiteSettings
        before = fingerprint()
        client = Client(HTTP_HOST='127.0.0.1')
        results = {'sourceSha': os.environ['REHEARSAL_SOURCE_SHA'], 'modes': {}}
        for mode, enabled in [('off',False),('on',True),('rollback',False)]:
            with override_settings(STUDIO_V4_RELEASE=enabled, STUDIO_V4_DERMA_DEW=False):
                home = client.get('/')
                assert home.status_code == 200
                assert (b'data-v4 ' in home.content) == enabled
                booking = client.get('/book-appointment/')
                assert booking.status_code == 200 and b'name="consent"' in booking.content
                assert b'studio-v4-avatar/' not in booking.content
                missing = client.get('/release-rehearsal-missing/')
                assert missing.status_code == 404
                results['modes'][mode] = {'home':200,'renderer':'V4' if enabled else 'legacy',
                    'booking':200, 'consentRequired':True, '404':404,
                    'homeHtmlSha256':hashlib.sha256(home.content).hexdigest()}
        assert results['modes']['off']['homeHtmlSha256'] == results['modes']['rollback']['homeHtmlSha256']
        with override_settings(STUDIO_V4_RELEASE=True):
            booking = client.get('/book-appointment/')
            soup=BeautifulSoup(booking.content,'html.parser')
            policy=soup.select_one('.v4-consultation-policy')
            text=soup.get_text(' ',strip=True)
            assert '500' in text and ('ten days' in text.lower() or '10 days' in text.lower())
            policy_record=SiteSettings.objects.first()
            assert str(policy_record.consultation_fee)=='500.00' and policy_record.follow_up_days==10 and policy_record.follow_up_included
            results['consultationPolicy']={'feeINR':500,'sameConcernIncludedFollowups':1,'withinDays':10,'preserved':True}
            held=[p for p in Page.objects.live().exclude(depth=1) if p.url and p.url.startswith('/areas/')]
            assert len(held)==19, len(held)
            sitemap=client.get('/sitemap.xml')
            assert sitemap.status_code==200
            held_checks=[]
            for p in held:
                response=client.get(p.url)
                markup=BeautifulSoup(response.content,'html.parser')
                robots=' '.join(n.get('content','') for n in markup.select('meta[name="robots"]'))
                assert response.status_code==200 and 'noindex' in robots
                assert p.url.encode() not in sitemap.content
                search=client.get('/search/',{'query':p.title})
                assert f'href="{p.url}"'.encode() not in search.content
                held_checks.append({'path':p.url,'status':200,'noindex':True,'sitemap':False,'search':False})
            results['heldAreas']=held_checks
            search=client.get('/search/?query=acne')
            searchsoup=BeautifulSoup(search.content,'html.parser')
            assert 'noindex' in str(searchsoup.select('meta[name="robots"]'))
            assert '/treatments/' in search.content.decode()
            canonical=soup.select_one('link[rel="canonical"]')['href']
            assert canonical.startswith('http://127.0.0.1') or canonical.startswith('http://localhost')
            robots=client.get('/robots.txt').content.decode()
            assert 'Disallow: /' in robots
            results['origin']={'localCanonical':canonical,'localRobotsDisallow':True,'searchNoindex':True}
            paths=['/__co2-artwork/original.png','/__psoriasis-artwork/original.png',
                '/__eruptions-artwork/original.png','/__cystic-artwork/original.png',
                '/__page-artwork/eczema/original.png','/__artwork-review/p01-540.webp','/creative-lab/']
            results['protectedRoutes']={p:client.get(p).status_code for p in paths}
            assert set(results['protectedRoutes'].values()) == {404}
            assert b'data-v4 ' in client.get('/?prototype=studio&artwork-study=1').content
            assert not client.get('/').content.find(b'__cinematic-review/') >= 0
            # The fresh OFF artifact intentionally has no Derma manifest entries.
            # Probe HTML selection without pretending it is a licensed ON build.
            with override_settings(STUDIO_V4_DERMA_DEW=True, STORAGES={**settings.STORAGES,
                    'staticfiles':{'BACKEND':'django.contrib.staticfiles.storage.StaticFilesStorage'}}):
                assert b'studio-v4-avatar/dew.webp' in client.get('/book-appointment/').content
            with override_settings(STUDIO_V4_RELEASE=False, STUDIO_V4_DERMA_DEW=True):
                assert b'data-v4 ' not in client.get('/').content
            results['derma']={'defaultOff':True,'independentHtmlOnProbe':True,
                'licensedAssetsServed':False,'scope':'Template selector only; no rights approval'}
        with override_settings(STUDIO_V4_RELEASE=False):
            assert b'data-v4 ' not in client.get('/?prototype=studio&artwork-study=1').content
        assert client.get('/',HTTP_HOST='evil.invalid').status_code==400
        after=fingerprint()
        assert before==after
        results['preservedFingerprint']=after
        results['acceptedPrivateVisualFlagsInProductionDefault']={'cinematic':False,'atlas':False,'folio':False}
        save('cutover-rollback.json',results)
        print('Focused PostgreSQL cutover/rollback probes passed.')
    elif ACTION == 'fingerprint':
        save('restored-fingerprint.json', fingerprint())
        print('Wrote restored fingerprint.')
    else:
        raise SystemExit('Unknown action')
