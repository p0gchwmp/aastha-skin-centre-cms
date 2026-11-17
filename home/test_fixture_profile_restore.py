"""Raw fixture restoration must not generate or publish profile revisions."""
from unittest.mock import patch
from django.test import SimpleTestCase
from home.models import ClinicLocation, Doctor
from home.signals import create_clinic_page, create_doctor_page


class ProfileFixtureRestoreTests(SimpleTestCase):
    @patch('home.signals._create_profile_page')
    def test_profile_receivers_skip_raw_fixture_saves(self, create):
        for model, receiver in ((Doctor, create_doctor_page), (ClinicLocation, create_clinic_page)):
            with self.subTest(model=model.__name__):
                receiver(sender=model, instance=model(), raw=True)
        create.assert_not_called()

    @patch('home.signals._create_profile_page')
    def test_normal_editor_saves_keep_existing_profile_automation(self, create):
        for model, receiver in ((Doctor, create_doctor_page), (ClinicLocation, create_clinic_page)):
            instance=model()
            receiver(sender=model, instance=instance, raw=False)
            self.assertIs(create.call_args.kwargs['instance'], instance)
        self.assertEqual(create.call_count, 2)
