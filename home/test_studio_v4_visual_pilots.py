"""Private media boundaries: no query-string or production-host artwork promotion."""
from pathlib import Path
from tempfile import TemporaryDirectory
from django.test import SimpleTestCase,RequestFactory,override_settings
from django.http import Http404
from home.studio_v4_visual_pilots import enabled,serve,category_theme
from home.templatetags.studio_v4_visual_pilots import v8_article

@override_settings(STUDIO_V4_CINEMATIC_REVIEW=True,STUDIO_V4_VISUAL_PILOTS=True,ALLOWED_HOSTS=['localhost','www.aasthaskincentre.in'])
class VisualPilotBoundaries(SimpleTestCase):
 def setUp(self):self.factory=RequestFactory()
 def request(self,path='/',host='localhost'):return self.factory.get(path,HTTP_HOST=host)
 def test_host_and_settings_hold(self):
  self.assertTrue(enabled(self.request()))
  self.assertFalse(enabled(self.request('/?visual_pilots=1','www.aasthaskincentre.in')))
  self.assertFalse(enabled(self.request('/admin/')))
  with override_settings(STUDIO_V4_VISUAL_PILOTS=False):self.assertFalse(enabled(self.request('/?visual_pilots=1')))
 def test_whitelisted_media_and_separate_medical_gate(self):
  with TemporaryDirectory() as root,override_settings(STUDIO_V4_VISUAL_PILOT_ROOT=root,STUDIO_V4_MEDICAL_ART_REVIEW=False):
   for key,width in [('unknown',640),('exhibition',999),('whiteheads',640)]:
    with self.assertRaises(Http404):serve(self.request(),key,width)
   Path(root,'exhibition-640.webp').write_bytes(b'private test artwork')
   response=serve(self.request(),'exhibition',640)
   self.assertEqual(response['X-Robots-Tag'],'noindex, nofollow');self.assertTrue(response['Cache-Control'].startswith('private'))
   response.close()
   Path(root,'discovery-640.avif').write_bytes(b'private test AVIF')
   response=serve(self.request(),'discovery',640,'avif');self.assertEqual(response['Content-Type'],'image/avif');response.close()
   with self.assertRaises(Http404):serve(self.request(),'exhibition',640,'avif')
 def test_medical_context_requires_three_conditions(self):
  from types import SimpleNamespace
  context={'request':self.request('/blog/whiteheads/'),'page':SimpleNamespace(slug='whiteheads'),'complete_family':'article'}
  with override_settings(STUDIO_V4_MEDICAL_ART_REVIEW=True):
   self.assertTrue(v8_article(context));context['complete_family']='treatment';self.assertFalse(v8_article(context))
  context['complete_family']='article'
  with override_settings(STUDIO_V4_MEDICAL_ART_REVIEW=False):self.assertFalse(v8_article(context))
 def test_published_category_wins_over_first_guide_subject(self):
  self.assertEqual(category_theme('treatments','medical-dermatology')['key'],'medical')
  combined=category_theme('treatments','pigmentation-and-laser-treatments')
  self.assertEqual(combined['key'],'laser');self.assertEqual(combined['study_key'],'laser-facial-goggles')
  self.assertEqual(category_theme('treatments','minor-procedures-and-dermato-surgery')['key'],'medical')
  self.assertEqual(category_theme('conditions','scars-texture-and-skin-quality')['key'],'aesthetic')
  for key in ('acne','pigment','hair','medical','laser','aesthetic'):
   self.assertEqual(category_theme('treatments',key)['key'],key)
   self.assertTrue(category_theme('treatments',key)['mapped'])
 def test_future_unmapped_category_keeps_whole_collage(self):
  theme=category_theme('treatments','unreviewed-future-section')
  self.assertEqual(theme['key'],'collection');self.assertFalse(theme['mapped']);self.assertIsNone(theme['study'])
