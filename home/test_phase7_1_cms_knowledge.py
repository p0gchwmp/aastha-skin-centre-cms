"""Phase 7.1 tests: live Wagtail CMS-to-website & Derma Dew knowledge pipeline."""

from decimal import Decimal

from django.core.exceptions import ValidationError
from django.test import TestCase, override_settings
from wagtail.models import Site

from home.models import (
    ClinicFAQ,
    ClinicLocation,
    ClinicPage,
    ContentIndexPage,
    DermaDewKnowledgeEntry,
    HomePage,
    SiteSettings,
    TreatmentPage,
)


class Phase71CmsKnowledgePipelineTests(TestCase):
    def setUp(self):
        self.site = Site.objects.first()
        self.home = HomePage.objects.first() or self.site.root_page.specific

    def test_fee_change_in_cms_updates_derma_dew_index_automatically(self):
        with override_settings(STUDIO_V4_DERMA_DEW=True, STUDIO_V4_RELEASE=True):
            s = SiteSettings.for_site(self.site)
            s.consultation_fee = Decimal("750.00")
            s.follow_up_days = 15
            s.save()

            data = self.client.get("/__derma-dew/index.json").json()
            self.assertEqual(data["policy"]["feeAmount"], 750)
            self.assertEqual(data["policy"]["feeDisplay"], "₹750")
            self.assertEqual(data["policy"]["followUpDays"], 15)
            self.assertIn("₹750", data["policy"]["fee"])

    def test_clinic_timing_change_updates_both_website_and_derma_dew(self):
        with override_settings(STUDIO_V4_DERMA_DEW=True, STUDIO_V4_RELEASE=True):
            clinic = ClinicLocation(
                name="Karan Nagar Test",
                slug="karan-nagar",
                address="Lane 2, Karan Nagar, Jammu",
                reception_hours="10:00 AM–8:00 PM",
                doctor_hours="12:00 PM–4:00 PM",
                live=True,
                is_active=True,
            )
            clinic.save()
            rev = clinic.save_revision()
            rev.publish()

            locations_idx = ContentIndexPage(title="Locations", slug="locations", index_kind="clinics")
            self.home.add_child(instance=locations_idx)
            locations_idx.save_revision().publish()

            cp = ClinicPage(title="Karan Nagar", slug="karan-nagar", clinic=clinic)
            locations_idx.add_child(instance=cp)
            cp.save_revision().publish()

            data = self.client.get("/__derma-dew/index.json").json()
            kn = next(c for c in data["clinics"] if c["slug"] == "karan-nagar")
            self.assertIn("12:00 PM–4:00 PM", kn["doctorHours"])
            self.assertEqual(kn["schedule"]["doctorStartMin"], 12 * 60)
            self.assertEqual(kn["schedule"]["doctorEndMin"], 16 * 60)

            # Public page renders updated clinic record hours too
            page_resp = self.client.get(cp.url)
            self.assertEqual(page_resp.status_code, 200)
            self.assertContains(page_resp, "12:00 PM–4:00 PM")

    def test_treatment_description_update_propagates_to_derma_dew(self):
        with override_settings(STUDIO_V4_DERMA_DEW=True, STUDIO_V4_RELEASE=True):
            idx = ContentIndexPage(title="Treatments", slug="treatments", index_kind="treatments")
            self.home.add_child(instance=idx)
            idx.save_revision().publish()

            tp = TreatmentPage(
                title="Acne Treatment",
                slug="acne-treatment",
                introduction="Initial acne summary.",
            )
            idx.add_child(instance=tp)
            tp.save_revision().publish()

            tp.introduction = "Updated dermatologist-led acne evaluation summary in Jammu."
            tp.save_revision().publish()

            data = self.client.get("/__derma-dew/index.json").json()
            entry = next(t for t in data["treatments"] if t["slug"] == "acne-treatment")
            self.assertIn("Updated dermatologist-led acne evaluation summary", entry["summary"])

    def test_knowledge_entry_draft_publish_validation_and_revision_rollback(self):
        with override_settings(STUDIO_V4_DERMA_DEW=True, STUDIO_V4_RELEASE=True):
            # Validation rejects approved entry without source citation or linked page
            invalid = DermaDewKnowledgeEntry(
                title="Parking Info",
                slug="parking-info",
                approved_answer="Parking is available near Karan Nagar lane.",
                review_status="approved",
                source_citation="",
            )
            with self.assertRaises(ValidationError):
                invalid.full_clean()

            # Draft entry MUST NOT appear in Derma Dew live index
            entry = DermaDewKnowledgeEntry(
                title="Clinic Parking Guidance",
                slug="clinic-parking-guidance",
                category="clinic_policy",
                synonyms_csv="parking, car parking, where to park",
                approved_answer="Visitors can ask reception for nearby parking guidance before arriving.",
                source_citation="Aastha Clinic Visit Guide",
                review_status="approved",
                live=False,
                is_active=True,
            )
            entry.full_clean()
            entry.save()
            rev1 = entry.save_revision()

            data_draft = self.client.get("/__derma-dew/index.json").json()
            self.assertEqual(len(data_draft["knowledgeEntries"]), 0)

            # Publish rev1 -> immediately visible with authoritative source tag!
            rev1.publish()
            data_live = self.client.get("/__derma-dew/index.json").json()
            self.assertEqual(len(data_live["knowledgeEntries"]), 1)
            live_item = data_live["knowledgeEntries"][0]
            self.assertEqual(live_item["sourceType"], "authoritative_cms_fact")
            self.assertEqual(live_item["citation"], "Aastha Clinic Visit Guide")
            self.assertIn("car parking", live_item["synonyms"])

            # Publish rev2, then roll back cleanly to rev1!
            entry.approved_answer = "Updated parking answer v2."
            rev2 = entry.save_revision()
            rev2.publish()
            self.assertEqual(
                self.client.get("/__derma-dew/index.json").json()["knowledgeEntries"][0]["answer"],
                "Updated parking answer v2.",
            )
            rev1.publish()
            self.assertIn(
                "nearby parking guidance",
                self.client.get("/__derma-dew/index.json").json()["knowledgeEntries"][0]["answer"],
            )

    def test_clinic_faq_publishes_to_derma_dew_index(self):
        with override_settings(STUDIO_V4_DERMA_DEW=True, STUDIO_V4_RELEASE=True):
            faq = ClinicFAQ(
                question="Do I need a prior referral to visit Dr. Cheena Langer?",
                answer="No referral is required; you may request a consultation directly through reception.",
                category="consultation",
                review_status="approved",
                is_active=True,
            )
            faq.full_clean()
            faq.save()
            faq.save_revision().publish()

            data = self.client.get("/__derma-dew/index.json").json()
            self.assertEqual(len(data["faqs"]), 1)
            self.assertEqual(data["faqs"][0]["sourceType"], "authoritative_cms_fact")
            self.assertIn("No referral is required", data["faqs"][0]["answer"])
