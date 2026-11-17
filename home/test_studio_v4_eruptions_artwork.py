"""Default-off private media and exact Wagtail destination, not artistic assertions."""
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from django.test import SimpleTestCase,RequestFactory,override_settings
from django.http import Http404
from home.studio_v4_eruptions_artwork import artwork_for,enabled,serve,ROUTE,ORIGINAL


@override_settings(STUDIO_V4_CINEMATIC_REVIEW=True,STUDIO_V4_PAGE_ARTWORK_REVIEW=True,
                   STUDIO_V4_ERUPTIONS_ARTWORK_REVIEW=True,ALLOWED_HOSTS=['localhost','www.aasthaskincentre.in'])
class EruptionsArtworkBoundaryTests(SimpleTestCase):
    def request(self,path=ROUTE,host='localhost'):return RequestFactory().get(path,HTTP_HOST=host)

    def test_exact_article_and_private_default_off_contract(self):
        context={'request':self.request(),'page':SimpleNamespace(slug='acne-like-eruptions'),'complete_family':'article'}
        self.assertEqual(artwork_for(context)['key'],'eruptions')
        for change in [{'page':SimpleNamespace(slug='cystic-acne')},{'complete_family':'treatment'},{'request':self.request('/blog/whiteheads/')}]:self.assertIsNone(artwork_for({**context,**change}))
        self.assertFalse(enabled(self.request(ROUTE+'?eruptions-artwork=1','www.aasthaskincentre.in')))
        with override_settings(STUDIO_V4_ERUPTIONS_ARTWORK_REVIEW=False):
            self.assertFalse(enabled(self.request(ROUTE+'?eruptions-artwork=1')))
            self.assertIsNone(artwork_for(context))

    def test_allowlisted_original_and_encoded_files_require_all_review_gates(self):
        with TemporaryDirectory()as root,override_settings(STUDIO_V4_ERUPTIONS_ARTWORK_ROOT=root):
            Path(root,'originals').mkdir();Path(root,'renditions').mkdir();Path(root,'originals',ORIGINAL).write_bytes(b'fixture')
            for kind in ['avif','webp']:
                Path(root,'renditions','eruptions-800.'+kind).write_bytes(b'fixture')
                response=serve(self.request(),800,kind);self.assertEqual(response['Content-Type'],'image/'+kind);self.assertEqual(response['X-Robots-Tag'],'noindex, nofollow');self.assertTrue(response['Cache-Control'].startswith('private'));response.close()
            response=serve(self.request());self.assertEqual(response['Content-Type'],'image/png');response.close()
            for width,kind in [(999,'avif'),(800,'jpg')]:
                with self.assertRaises(Http404):serve(self.request(),width,kind)
            for flag in ['STUDIO_V4_ERUPTIONS_ARTWORK_REVIEW','STUDIO_V4_PAGE_ARTWORK_REVIEW','STUDIO_V4_CINEMATIC_REVIEW']:
                with override_settings(**{flag:False}):
                    with self.assertRaises(Http404):serve(self.request(),800,'avif')
