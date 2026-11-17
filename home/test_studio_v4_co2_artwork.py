"""Only the new private artwork contract and media boundary."""
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from django.test import SimpleTestCase,RequestFactory,override_settings
from django.http import Http404
from home.studio_v4_co2_artwork import artwork_for,serve,ROUTE,ORIGINAL


@override_settings(STUDIO_V4_CINEMATIC_REVIEW=True,STUDIO_V4_PAGE_ARTWORK_REVIEW=True,
                   STUDIO_V4_CO2_ARTWORK_REVIEW=True,ALLOWED_HOSTS=['localhost','www.aasthaskincentre.in'])
class Co2ArtworkBoundaryTests(SimpleTestCase):
    def request(self,path=ROUTE,host='localhost'):return RequestFactory().get(path,HTTP_HOST=host)

    def test_exact_guide_family_and_default_off_flag(self):
        context={'request':self.request(),'page':SimpleNamespace(slug='fractional-co2-laser'),'complete_family':'treatment'}
        self.assertEqual(artwork_for(context)['key'],'co2')
        for change in [{'page':SimpleNamespace(slug='psoriasis-treatment')},{'complete_family':'article'},{'request':self.request('/treatments/')}]:self.assertIsNone(artwork_for({**context,**change}))
        with override_settings(STUDIO_V4_CO2_ARTWORK_REVIEW=False):
            self.assertIsNone(artwork_for({**context,'request':self.request(ROUTE+'?review=1')}))

    def test_original_and_encoded_files_require_all_private_gates(self):
        with TemporaryDirectory()as root,override_settings(STUDIO_V4_CO2_ARTWORK_ROOT=root):
            Path(root,'originals').mkdir();Path(root,'renditions').mkdir();Path(root,'originals',ORIGINAL).write_bytes(b'private original')
            for kind in ['webp','avif']:
                Path(root,'renditions','co2-800.'+kind).write_bytes(b'private rendition')
                response=serve(self.request(),800,kind);self.assertTrue(response['Cache-Control'].startswith('private'));self.assertEqual(response['X-Robots-Tag'],'noindex, nofollow');response.close()
            response=serve(self.request());self.assertEqual(b''.join(response.streaming_content),b'private original');response.close()
            with self.assertRaises(Http404):serve(self.request(host='www.aasthaskincentre.in'))
            for flag in ['STUDIO_V4_CO2_ARTWORK_REVIEW','STUDIO_V4_PAGE_ARTWORK_REVIEW','STUDIO_V4_CINEMATIC_REVIEW']:
                with override_settings(**{flag:False}):
                    with self.assertRaises(Http404):serve(self.request('/__co2-artwork/original.png?review=1'))
            for width,kind in [(1536,'webp'),(800,'jpg')]:
                with self.assertRaises(Http404):serve(self.request(),width,kind)

    def test_native_dimensions_and_phone_cap_preserve_full_frame(self):
        art=artwork_for({'request':self.request(),'page':SimpleNamespace(slug='fractional-co2-laser'),'complete_family':'treatment'})
        self.assertEqual((art['width'],art['height']),(1122,1402))
        self.assertNotIn('960',art['mobile_avif_srcset']);self.assertNotIn('1122',art['mobile_srcset'])
        self.assertIn('1122',art['full'])
