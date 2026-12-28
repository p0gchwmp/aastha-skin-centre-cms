"""Phase 7.4 tests: Privacy-conscious aggregate insights, zero-PII enforcement & funnel separation."""

import json

from django.contrib.auth import get_user_model
from django.test import TestCase

from home.models import AppointmentRequest, DailyAggregateMetric


class Phase74InsightsTests(TestCase):
    def test_aggregate_endpoint_rejects_pii_respects_consent_and_records_safe_counters(self):
        # Rejects any PII or medical field
        for bad in (
            {"metricKey": "dew_assistant_opened", "consent": True, "name": "Aarav"},
            {"metricKey": "dew_assistant_opened", "consent": True, "mobile": "9876543210"},
            {"metricKey": "dew_assistant_opened", "consent": True, "concern": "acne"},
            {"metricKey": "dew_assistant_opened", "consent": True, "transcript": "my rash"},
            {"metricKey": "arbitrary_unknown_key", "consent": True},
        ):
            r = self.client.post("/__metrics/aggregate/", data=json.dumps(bad), content_type="application/json")
            self.assertEqual(r.status_code, 400)

        # Without consent -> does NOT record
        no_consent = self.client.post(
            "/__metrics/aggregate/",
            data=json.dumps({"metricKey": "dew_whatsapp_handoff_initiated", "dimension": "paloura", "consent": False}),
            content_type="application/json",
        )
        self.assertEqual(no_consent.status_code, 200)
        self.assertFalse(no_consent.json()["recorded"])
        self.assertEqual(DailyAggregateMetric.objects.count(), 0)

        # With explicit consent -> records zero-PII aggregate counter
        ok = self.client.post(
            "/__metrics/aggregate/",
            data=json.dumps({"metricKey": "dew_whatsapp_handoff_initiated", "dimension": "paloura", "consent": True}),
            content_type="application/json",
        )
        self.assertEqual(ok.status_code, 200)
        self.assertTrue(ok.json()["recorded"])
        self.assertEqual(DailyAggregateMetric.objects.get(metric_key="dew_whatsapp_handoff_initiated").count, 1)

    def test_admin_insights_distinguishes_whatsapp_handoff_from_confirmed_appointments(self):
        self.client.post(
            "/__metrics/aggregate/",
            data=json.dumps({"metricKey": "dew_whatsapp_handoff_initiated", "dimension": "paloura", "consent": True}),
            content_type="application/json",
        )
        AppointmentRequest.objects.create(
            requester_name="Synthetic Confirmed",
            requester_mobile="9000000010",
            branch_slug="paloura",
            status="confirmed",
            consent_recorded=True,
        )

        # Unauthenticated blocked
        self.assertIn(self.client.get("/admin/website-insights/").status_code, {302, 403})

        User = get_user_model()
        admin = User.objects.create_superuser("insights_admin", "ins@example.invalid", "StrongPass!123")
        self.client.force_login(admin)
        resp = self.client.get("/admin/website-insights/")
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Prepared only &mdash; NOT confirmed")
        self.assertContains(resp, "Staff-confirmed visits")
        self.assertNotContains(resp, "Synthetic Confirmed")
        self.assertNotContains(resp, "9000000010")
