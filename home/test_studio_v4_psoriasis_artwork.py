"""New private asset boundary and exact published-guide contract."""
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from django.test import SimpleTestCase,RequestFactory,override_settings
from django.http import Http404
from home.studio_v4_psoriasis_artwork import artwork_for,serve,ROUTE,ORIGINAL,ALTERNATIVE_ORIGINAL


@override_settings(STUDIO_V4_CINEMATIC_REVIEW=True,STUDIO_V4_PAGE_ARTWORK_REVIEW=True,
                   STUDIO_V4_PSORIASIS_ARTWORK_REVIEW=True,ALLOWED_HOSTS=['localhost','www.aasthaskincentre.in'])
class PsoriasisArtworkBoundaryTests(SimpleTestCase):
    def request(self,path=ROUTE,host='localhost'):
        return RequestFactory().get(path,HTTP_HOST=host)

    def test_g2_is_settings_only_and_g1_original_remains_default(self):
        context={'request':self.request(ROUTE+'?candidate=G2'),'page':SimpleNamespace(slug='psoriasis-treatment'),'complete_family':'treatment'}
        self.assertEqual(artwork_for(context)['title'],'Intervals in Blue')
        with TemporaryDirectory() as root,override_settings(STUDIO_V4_PSORIASIS_ARTWORK_ROOT=root):
            Path(root,'originals').mkdir()
            Path(root,'originals',ORIGINAL).write_bytes(b'preserved G1')
            Path(root,'originals',ALTERNATIVE_ORIGINAL).write_bytes(b'fresh G2')
            with override_settings(STUDIO_V4_PSORIASIS_CANDIDATE='G2'):
                self.assertEqual(artwork_for(context)['title'],'The Space Between')
                response=serve(self.request());self.assertEqual(b''.join(response.streaming_content),b'fresh G2');response.close()
            with override_settings(STUDIO_V4_PSORIASIS_CANDIDATE='unknown'):
                self.assertIsNone(artwork_for(context))
                with self.assertRaises(Http404):serve(self.request())

    def test_exact_destination_family_and_default_off_gate(self):
        context={'request':self.request(),'page':SimpleNamespace(slug='psoriasis-treatment'),'complete_family':'treatment'}
        self.assertEqual(artwork_for(context)['key'],'psoriasis')
        for change in [{'page':SimpleNamespace(slug='eczema')},{'complete_family':'article'},{'request':self.request('/treatments/')}]:
            self.assertIsNone(artwork_for({**context,**change}))
        with override_settings(STUDIO_V4_PSORIASIS_ARTWORK_REVIEW=False):
            self.assertIsNone(artwork_for({**context,'request':self.request(ROUTE+'?review=1')}))

    def test_original_and_renditions_cannot_bypass_private_gates(self):
        with TemporaryDirectory() as root,override_settings(STUDIO_V4_PSORIASIS_ARTWORK_ROOT=root):
            Path(root,'originals').mkdir();Path(root,'renditions').mkdir()
            Path(root,'originals',ORIGINAL).write_bytes(b'private fixture')
            Path(root,'renditions','psoriasis-800.avif').write_bytes(b'private fixture')
            for width,kind in [(None,'webp'),(800,'avif')]:
                response=serve(self.request(),width,kind)
                self.assertEqual(b''.join(response.streaming_content),b'private fixture')
                self.assertTrue(response['Cache-Control'].startswith('private'))
                self.assertEqual(response['X-Robots-Tag'],'noindex, nofollow');response.close()
                with self.assertRaises(Http404):serve(self.request(host='www.aasthaskincentre.in'),width,kind)
                for flag in ['STUDIO_V4_PSORIASIS_ARTWORK_REVIEW','STUDIO_V4_PAGE_ARTWORK_REVIEW','STUDIO_V4_CINEMATIC_REVIEW']:
                    with override_settings(**{flag:False}):
                        with self.assertRaises(Http404):serve(self.request('/__psoriasis-artwork/800.avif?review=1'),width,kind)
            for width,kind in [(999,'avif'),(800,'jpg')]:
                with self.assertRaises(Http404):serve(self.request(),width,kind)

    def test_phone_sources_and_opening_budget_do_not_load_inspection_master(self):
        art=artwork_for({'request':self.request(),'page':SimpleNamespace(slug='psoriasis-treatment'),'complete_family':'treatment'})
        self.assertNotIn('1536',art['srcset']);self.assertNotIn('1536',art['avif_srcset'])
        self.assertNotIn('960',art['mobile_avif_srcset'])
        self.assertEqual(art['width']/art['height'],1.5)
        self.assertIn('1536',art['full'])
