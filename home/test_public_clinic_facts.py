from decimal import Decimal

from django.core.management import call_command
from django.test import TestCase
from wagtail.models import Site

from home.models import ClinicLocation, SiteSettings


class PublicClinicFactsSyncTests(TestCase):
    def test_known_legacy_hours_are_reconciled(self):
        karan = ClinicLocation.objects.create(
            name="Karan Nagar",
            slug="karan-nagar",
            address="Test address",
            reception_hours="Mon–Sat 10:00 AM–8:00 PM\nSun 10:00 AM–3:00 PM",
            doctor_hours="11:00 AM–3:00 PM",
            procedure_hours="Mon–Sat 11:00 AM–8:00 PM\nSun 11:00 AM–3:00 PM",
        )
        paloura = ClinicLocation.objects.create(
            name="Paloura Chowk",
            slug="paloura",
            address="Test address",
            reception_hours="Mon–Sat 10:00 AM–8:00 PM\nSun 10:00 AM–2:00 PM",
            doctor_hours="Daily 6:00 PM–8:00 PM",
            procedure_hours="Mon–Sat 10:00 AM–8:00 PM\nSun 10:30 AM–12:00 PM",
        )

        call_command("sync_public_clinic_facts")
        karan.refresh_from_db()
        paloura.refresh_from_db()

        self.assertEqual(karan.reception_hours, "10:00 AM–8:00 PM")
        self.assertEqual(karan.doctor_hours, "Monday–Saturday: 11:00 AM–4:00 PM\nSunday: 11:00 AM–3:00 PM")
        self.assertEqual(karan.procedure_hours, "Mon–Sat 11:00 AM–8:00 PM")
        self.assertEqual(paloura.reception_hours, "10:00 AM–8:00 PM")
        self.assertEqual(paloura.doctor_hours, "Monday–Saturday: 6:00 PM–8:00 PM\nSunday: 10:30 AM–12:00 PM")
        self.assertEqual(paloura.procedure_hours, "Mon–Sat 10:00 AM–8:00 PM")

    def test_editor_managed_hours_are_preserved(self):
        clinic = ClinicLocation.objects.create(
            name="Karan Nagar",
            slug="karan-nagar",
            address="Test address",
            reception_hours="Custom reception hours",
            doctor_hours="Custom doctor hours",
            procedure_hours="Custom procedure hours",
        )

        call_command("sync_public_clinic_facts")
        clinic.refresh_from_db()

        self.assertEqual(clinic.reception_hours, "Custom reception hours")
        self.assertEqual(clinic.doctor_hours, "Custom doctor hours")
        self.assertEqual(clinic.procedure_hours, "Custom procedure hours")

    def test_policy_publication_requires_explicit_option(self):
        policy = SiteSettings.for_site(Site.objects.get(is_default_site=True))
        policy.consultation_fee = Decimal("710.00")
        policy.follow_up_days = 21
        policy.save()
        call_command("sync_public_clinic_facts")
        policy.refresh_from_db()
        self.assertFalse(policy.studio_publish_consultation_policy)
        self.assertEqual(policy.consultation_fee, Decimal("710.00"))
        self.assertEqual(policy.follow_up_days, 21)

        call_command("sync_public_clinic_facts", publish_studio_v4_policy=True)
        policy.refresh_from_db()
        self.assertTrue(policy.studio_publish_consultation_policy)
        self.assertEqual(policy.consultation_fee, Decimal("500.00"))
        self.assertEqual(policy.currency_symbol, "₹")
        self.assertEqual(policy.follow_up_days, 10)
        self.assertTrue(policy.follow_up_included)
