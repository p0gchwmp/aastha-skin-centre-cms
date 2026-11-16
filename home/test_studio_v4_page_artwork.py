"""Private media gates and exact page/family contracts, not decorative DOM assertions."""
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from django.http import Http404
from django.test import SimpleTestCase, RequestFactory, override_settings
from home.studio_v4_page_artwork import artwork_for, enabled, serve, STUDIES


@override_settings(STUDIO_V4_CINEMATIC_REVIEW=True, STUDIO_V4_PAGE_ARTWORK_REVIEW=True,
                   ALLOWED_HOSTS=['localhost', 'www.aasthaskincentre.in'])
class PageArtworkBoundaryTests(SimpleTestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def request(self, path='/', host='localhost'):
        return self.factory.get(path, HTTP_HOST=host)

    def test_feature_host_admin_and_query_cannot_promote_media(self):
        self.assertTrue(enabled(self.request()))
        self.assertFalse(enabled(self.request('/?page-artwork=1', 'www.aasthaskincentre.in')))
        self.assertFalse(enabled(self.request('/admin/')))
        with override_settings(STUDIO_V4_PAGE_ARTWORK_REVIEW=False):
            self.assertFalse(enabled(self.request('/?page-artwork=1')))

    def test_only_exact_published_page_and_family_receive_artwork(self):
        for key, study in STUDIES.items():
            context = {'request': self.request(study['route']), 'page': SimpleNamespace(slug=study['route'].strip('/').split('/')[-1]), 'complete_family': study['family']}
            selected = artwork_for(context)
            if study.get('placement_enabled', True):
                self.assertEqual(selected['key'], key)
            else:
                self.assertIsNone(selected)
            context['complete_family'] = 'directory'
            self.assertIsNone(artwork_for(context))
            context['complete_family'] = study['family']
            context['page'] = SimpleNamespace(slug='whiteheads')
            self.assertIsNone(artwork_for(context))
        self.assertIsNone(artwork_for({'request': self.request('/blog/whiteheads/')}))

    def test_allowlisted_originals_and_renditions_stay_private(self):
        with TemporaryDirectory() as root, override_settings(STUDIO_V4_PAGE_ARTWORK_ROOT=root):
            for key, width in [('unknown', 640), ('eczema', 999), ('whiteheads', 640)]:
                with self.assertRaises(Http404):
                    serve(self.request(), key, width)
            Path(root, 'renditions').mkdir()
            Path(root, 'originals').mkdir()
            Path(root, 'renditions/eczema-640.webp').write_bytes(b'private fixture')
            Path(root, 'renditions/eczema-700.avif').write_bytes(b'private AVIF fixture')
            Path(root, 'originals/A-shelter-in-the-weather.png').write_bytes(b'private fixture original')
            for width, kind in [(640, 'image/webp'), (None, 'image/png')]:
                response = serve(self.request(), 'eczema', width)
                self.assertEqual(response['Content-Type'], kind)
                self.assertEqual(response['X-Robots-Tag'], 'noindex, nofollow')
                self.assertTrue(response['Cache-Control'].startswith('private'))
                response.close()
            response = serve(self.request(), 'eczema', 700, 'avif')
            self.assertEqual(response['Content-Type'], 'image/avif')
            self.assertEqual(response['X-Robots-Tag'], 'noindex, nofollow')
            response.close()
            with self.assertRaises(Http404):
                serve(self.request(), 'laser-hair', 700, 'avif')
            with override_settings(STUDIO_V4_PAGE_ARTWORK_REVIEW=False):
                with self.assertRaises(Http404):
                    serve(self.request(), 'eczema', 640)

    def test_p02_is_retained_while_post_acne_study_is_archived(self):
        self.assertEqual(STUDIES['post-acne']['placement'], 'band')
        self.assertFalse(STUDIES['post-acne']['placement_enabled'])
        self.assertEqual(len(STUDIES), 4)
        self.assertNotIn('whiteheads', STUDIES)
