"""Studio V3 is a local renderer; published CMS truth remains authoritative."""
import os
from unittest.mock import patch
from django.test import RequestFactory, override_settings
from home import test_studio as studio_tests
from types import SimpleNamespace
from home.complete_preview import studio_v3_enabled
from home.templatetags.editorial_studio_v3 import v3_doctor_slot


@override_settings(STUDIO_V3_LOCAL_REVIEW=True, ROOT_URLCONF='tools.studio_v3_urls')
class StudioV3ContractTests(studio_tests.StudioContractTests):
    directory_preview_marker = 'data-v3-guide-image'
    journal_marker = 'data-v3-journal'
    def test_v3_requires_every_local_boundary_and_keeps_v2(self):
        factory = RequestFactory()
        with patch.dict(os.environ, {'AASTHA_EDITORIAL_V37': '1'}):
            self.assertTrue(studio_v3_enabled(factory.get('/')))
            for path, host in [('/?prototype=studio-v2', 'testserver'),
                               ('/', 'www.aasthaskincentre.in'),
                               ('/admin/', 'testserver')]:
                self.assertFalse(studio_v3_enabled(factory.get(path, HTTP_HOST=host)))
            response = self.client.get('/?prototype=studio-v2')
            self.assertNotContains(response, 'data-v3 ')
        with override_settings(STUDIO_V3_LOCAL_REVIEW=False):
            self.assertFalse(studio_v3_enabled(factory.get('/')))
        with patch.dict(os.environ, {'AASTHA_EDITORIAL_V37': '0'}):
            self.assertFalse(studio_v3_enabled(factory.get('/')))

    def test_lab_is_guarded_and_noindex(self):
        response = self.get('/creative-lab/')
        self.assertEqual(response.status_code, 200)
        self.assertIn('noindex', response.headers['X-Robots-Tag'])
        self.assertContains(response, 'data-lab-board')
        with override_settings(STUDIO_V3_LOCAL_REVIEW=False):
            self.assertEqual(self.get('/creative-lab/').status_code, 404)

    def test_locations_show_actual_actions_and_approved_slots(self):
        with override_settings(STUDIO_V4_LOCAL_REVIEW=False):
            response = self.get('/locations/')
        self.assertContains(response, 'data-v3-clinic-panel')
        self.assertContains(response, '11:00 AM–3:00 PM')
        self.assertContains(response, '6:00 PM–8:00 PM')
        self.assertContains(response, 'Directions')
        self.assertContains(response, 'Copy address')
        self.assertNotContains(response, '10:30')
        self.assertEqual(v3_doctor_slot(SimpleNamespace(slug='not-a-branch')), 'Confirm with reception')

    def test_context_tools_do_not_replace_published_content_or_requests(self):
        for path, marker in [('/treatments/acne-scar-treatment/', 'data-v3-reading-points'),
                             ('/treatments/', self.directory_preview_marker),
                             ('/blog/', self.journal_marker),
                             ('/dr-cheena-langer/', 'data-v3-profile-chapter'),
                             ('/book-appointment/', 'data-v3-form-progress')]:
            with self.subTest(path=path):
                self.assertContains(self.get(path), marker)
