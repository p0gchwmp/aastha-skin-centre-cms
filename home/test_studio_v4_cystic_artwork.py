"""Review boundary and original/derivative allowlist for one new study."""
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from django.http import Http404
from django.test import SimpleTestCase, RequestFactory, override_settings
from home.studio_v4_cystic_artwork import artwork_for, enabled, serve, ROUTE, ORIGINAL


@override_settings(STUDIO_V4_CINEMATIC_REVIEW=True, STUDIO_V4_PAGE_ARTWORK_REVIEW=True,
                   STUDIO_V4_CYSTIC_ARTWORK_REVIEW=True, ALLOWED_HOSTS=['localhost', 'www.aasthaskincentre.in'])
class CysticArtworkBoundaryTests(SimpleTestCase):
    def request(self, path=ROUTE, host='localhost'):
        return RequestFactory().get(path, HTTP_HOST=host)

    def test_comparison_choices_are_settings_only_and_original_stays_default(self):
        context = {'request': self.request(ROUTE + '?candidate=E2&layout=B'), 'page': SimpleNamespace(slug='cystic-acne'), 'complete_family': 'article'}
        self.assertEqual(artwork_for(context)['candidate'], 'E1')
        self.assertEqual(artwork_for(context)['layout'], 'A')
        with override_settings(STUDIO_V4_CYSTIC_CANDIDATE='E2', STUDIO_V4_CYSTIC_LAYOUT='B'):
            self.assertEqual(artwork_for(context)['candidate'], 'E2')
            self.assertEqual(artwork_for(context)['layout'], 'B')
        with override_settings(STUDIO_V4_CYSTIC_CANDIDATE='unknown'):
            self.assertIsNone(artwork_for(context))
            with self.assertRaises(Http404): serve(self.request())

    def test_exact_route_slug_family_and_default_off_boundary(self):
        context = {'request': self.request(), 'page': SimpleNamespace(slug='cystic-acne'), 'complete_family': 'article'}
        self.assertEqual(artwork_for(context)['key'], 'cystic')
        for change in [{'complete_family': 'treatment'}, {'page': SimpleNamespace(slug='whiteheads')},
                       {'request': self.request('/blog/cystic-acne-extra/')}, {'request': self.request('/admin/')}]:
            self.assertIsNone(artwork_for({**context, **change}))
        with override_settings(STUDIO_V4_CYSTIC_ARTWORK_REVIEW=False):
            self.assertFalse(enabled(self.request(ROUTE + '?cystic-artwork=1')))
            self.assertIsNone(artwork_for(context))
        self.assertFalse(enabled(self.request(ROUTE + '?cystic-artwork=1', 'www.aasthaskincentre.in')))

    def test_only_allowlisted_files_serve_under_all_review_gates(self):
        with TemporaryDirectory() as root, override_settings(STUDIO_V4_CYSTIC_ARTWORK_ROOT=root):
            Path(root, 'originals').mkdir(); Path(root, 'renditions').mkdir()
            Path(root, 'originals', ORIGINAL).write_bytes(b'original fixture')
            for kind in ['webp', 'avif']:
                Path(root, 'renditions', 'cystic-800.' + kind).write_bytes(b'derivative fixture')
                response = serve(self.request(), 800, kind)
                self.assertEqual(response['Content-Type'], 'image/' + kind)
                self.assertEqual(response['X-Robots-Tag'], 'noindex, nofollow')
                self.assertTrue(response['Cache-Control'].startswith('private'))
                response.close()
            response = serve(self.request()); self.assertEqual(response['Content-Type'], 'image/png'); response.close()
            for width, kind in [(801, 'avif'), (800, 'jpg')]:
                with self.assertRaises(Http404): serve(self.request(), width, kind)
            for setting in ['STUDIO_V4_CYSTIC_ARTWORK_REVIEW', 'STUDIO_V4_PAGE_ARTWORK_REVIEW', 'STUDIO_V4_CINEMATIC_REVIEW']:
                with override_settings(**{setting: False}):
                    with self.assertRaises(Http404): serve(self.request(), 800, 'avif')
