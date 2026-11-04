"""The complete local review is isolated and never rewrites CMS content."""
import os
from unittest.mock import patch
from django.test import RequestFactory,TestCase,override_settings
from home.complete_preview import enabled

@override_settings(COMPLETE_LOCAL_REVIEW=True,FLAGSHIP_LOCAL_REVIEW=True)
class CompleteBoundaryTests(TestCase):
    def test_only_explicit_loopback_setting_and_flag_enable_review(self):
        factory=RequestFactory()
        with patch.dict(os.environ,{'AASTHA_EDITORIAL_V37':'1'}):
            self.assertTrue(enabled(factory.get('/')))
            self.assertFalse(enabled(factory.get('/admin/')))
            self.assertFalse(enabled(factory.get('/?prototype=flagship-rich')))
            self.assertFalse(enabled(factory.get('/',HTTP_HOST='aastha-skin-centre-cms.onrender.com')))
        with patch.dict(os.environ,{'AASTHA_EDITORIAL_V37':'0'}):
            self.assertFalse(enabled(factory.get('/')))
        with override_settings(COMPLETE_LOCAL_REVIEW=False),patch.dict(os.environ,{'AASTHA_EDITORIAL_V37':'1'}):
            self.assertFalse(enabled(factory.get('/')))

    def test_home_has_shared_discoverable_navigation(self):
        with patch.dict(os.environ,{'AASTHA_EDITORIAL_V37':'1'}):
            response=self.client.get('/')
        self.assertEqual(response.status_code,200)
        self.assertContains(response,'ce-navigation')
        self.assertContains(response,'ce-footer')
        self.assertContains(response,'complete-experience.css')
        self.assertContains(response,'href="/privacy-policy/"')
        self.assertNotContains(response,'css/release-v24.css')

    def test_signature_comparison_is_preserved(self):
        with patch.dict(os.environ,{'AASTHA_EDITORIAL_V37':'1'}):
            response=self.client.get('/?prototype=flagship-rich')
        self.assertContains(response,'data-rich')
        self.assertNotContains(response,'ce-navigation')
        self.assertNotContains(response,'complete-experience.css')
