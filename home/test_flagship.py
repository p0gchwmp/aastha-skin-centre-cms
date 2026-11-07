"""The creative workbench must never become a public renderer by query string."""
import os
from django.templatetags.static import static
from unittest.mock import patch

from django.test import TestCase, override_settings


@override_settings(FLAGSHIP_LOCAL_REVIEW=False)
class FlagshipIsolationTests(TestCase):
    def request_home(self, host="testserver"):
        with patch.dict(os.environ, {"AASTHA_EDITORIAL_V37": "1"}):
            return self.client.get("/?prototype=flagship", HTTP_HOST=host)

    @override_settings(DEBUG=True)
    def test_loopback_debug_can_open_complete_homepage(self):
        response = self.request_home()
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "data-flagship")
        self.assertEqual(response.content.count(b"<h1 "), 1)
        for chapter in ("skin-atlas", "treatment-exhibition", "the-doctor",
                        "care-experience", "practice-scope", "skin-notes",
                        "our-clinics", "before-your-visit"):
            self.assertContains(response, f'id="{chapter}"')
        self.assertContains(response, static('css/editorial-flagship.css'))
        self.assertNotContains(response, static('css/release-v24.css'))
        self.assertNotContains(response, static('css/editorial-v37-home.css'))

    @override_settings(DEBUG=False)
    def test_non_debug_does_not_allow_flagship(self):
        response = self.request_home()
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "data-flagship")
        self.assertContains(response, static('css/release-v24.css'))

    @override_settings(DEBUG=False, FLAGSHIP_LOCAL_REVIEW=True)
    def test_explicit_local_static_review_can_render_without_debug(self):
        self.assertContains(self.request_home(), "data-flagship")

    @override_settings(DEBUG=False, FLAGSHIP_LOCAL_REVIEW=True)
    def test_static_review_setting_still_rejects_hosted_aliases(self):
        response = self.request_home("aastha-skin-centre-cms.onrender.com")
        self.assertNotContains(response, "data-flagship")

    @override_settings(DEBUG=True)
    def test_hosted_alias_does_not_allow_flagship(self):
        response = self.request_home("aastha-skin-centre-cms.onrender.com")
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "data-flagship")

    @override_settings(DEBUG=True)
    def test_flag_off_preserves_legacy_renderer(self):
        with patch.dict(os.environ, {"AASTHA_EDITORIAL_V37": "0"}):
            response = self.client.get("/?prototype=flagship")
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "data-flagship")
        self.assertContains(response, static('css/release-v24.css'))

    @override_settings(DEBUG=True)
    def test_old_prototype_keeps_its_original_renderer(self):
        with patch.dict(os.environ, {"AASTHA_EDITORIAL_V37": "1"}):
            response = self.client.get("/?prototype=v5-1")
        self.assertContains(response, "data-v51")
        self.assertNotContains(response, "data-flagship")

    @override_settings(DEBUG=True)
    def test_query_does_not_activate_flagship_on_other_page_families(self):
        from home.context_processors import site_collections
        from django.test import RequestFactory
        request = RequestFactory().get("/locations/?prototype=flagship")
        with patch.dict(os.environ, {"AASTHA_EDITORIAL_V37": "1"}):
            self.assertFalse(site_collections(request)["flagship_preview_enabled"])
