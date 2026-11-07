"""Boundary and integration checks for the local Care Edition selector."""
import os
from django.templatetags.static import static
from unittest.mock import patch

from django.test import RequestFactory, TestCase, override_settings

from home.complete_preview import care_enabled


@override_settings(CARE_LOCAL_REVIEW=True, CARE_DEFAULT_HOME=True,
                   COMPLETE_LOCAL_REVIEW=True, RICHNESS_LOCAL_REVIEW=True,
                   FLAGSHIP_LOCAL_REVIEW=True, COMPLETE_DEFAULT_VARIANT="richness")
class CareEditionBoundaryTests(TestCase):
    def test_candidate_stays_on_loopback_home_with_flag_enabled(self):
        factory = RequestFactory()
        with patch.dict(os.environ, {"AASTHA_EDITORIAL_V37": "1"}):
            self.assertTrue(care_enabled(factory.get("/")))
            for url in ["/admin/", "/book-appointment/", "/?prototype=richness",
                        "/?prototype=flagship-rich"]:
                self.assertFalse(care_enabled(factory.get(url)))
            self.assertFalse(care_enabled(factory.get(
                "/", HTTP_HOST="aasthaskincentre.in"
            )))
        with patch.dict(os.environ, {"AASTHA_EDITORIAL_V37": "0"}):
            self.assertFalse(care_enabled(factory.get("/")))

    def test_candidate_and_baseline_select_distinct_templates(self):
        with patch.dict(os.environ, {"AASTHA_EDITORIAL_V37": "1"}):
            candidate = self.client.get("/")
            baseline = self.client.get("/?prototype=richness")
        self.assertContains(candidate, "data-care-edition")
        self.assertContains(candidate, static('css/care-edition.css'))
        self.assertContains(candidate, static('ui/care-edition.js'))
        self.assertContains(candidate, "Your skin.")
        self.assertNotContains(baseline, "data-care-edition")
        self.assertNotContains(baseline, static('css/care-edition.css'))

    def test_homepage_remains_available_in_the_wagtail_editor(self):
        from django.contrib.auth import get_user_model
        from home.models import HomePage
        user = get_user_model().objects.create_superuser(
            username="care-editor-test", email="editor@example.invalid", password="local-test-only"
        )
        self.client.force_login(user)
        home = HomePage.objects.first()
        response = self.client.get(f"/admin/pages/{home.pk}/edit/")
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "data-care-edition")
