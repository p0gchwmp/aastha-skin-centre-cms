"""Phase 7.3 tests: Private authenticated Reception Dashboard, RBAC, dedupe, audit & retention purge (synthetic data only)."""

from datetime import timedelta
import json

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.test import TestCase, override_settings
from django.utils import timezone

from home.models import AppointmentAuditEvent, AppointmentRequest


class Phase73ReceptionDashboardTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.admin = User.objects.create_superuser("reception_admin", "admin@example.invalid", "StrongPass!123")
        self.viewer = User.objects.create_user("reception_viewer", "viewer@example.invalid", "StrongPass!123", is_staff=True)
        self.no_perm_staff = User.objects.create_user("other_staff", "other@example.invalid", "StrongPass!123", is_staff=True)

        wagtail_access = Permission.objects.get(codename="access_admin")
        view_perm = Permission.objects.get(codename="view_appointmentrequest")
        self.viewer.user_permissions.add(wagtail_access, view_perm)
        self.no_perm_staff.user_permissions.add(wagtail_access)

    def test_public_intake_is_404_when_capture_gate_off(self):
        with override_settings(AASTHA_ENABLE_RECEPTION_CAPTURE=False):
            resp = self.client.post(
                "/__appointment-request/submit/",
                data=json.dumps({"name": "Aarav Synthetic", "mobile": "9000000001", "clinic": "Paloura Chowk", "consent": True}),
                content_type="application/json",
            )
            self.assertEqual(resp.status_code, 404)
            self.assertEqual(AppointmentRequest.objects.count(), 0)

    def test_intake_requires_consent_prevents_duplicates_and_never_auto_confirms(self):
        with override_settings(AASTHA_ENABLE_RECEPTION_CAPTURE=True):
            # Missing consent rejected
            bad = self.client.post(
                "/__appointment-request/submit/",
                data=json.dumps({"name": "Aarav Synthetic", "mobile": "9000000001", "clinic": "Paloura Chowk", "consent": False}),
                content_type="application/json",
            )
            self.assertEqual(bad.status_code, 400)

            payload = {
                "name": "Aarav Synthetic",
                "mobile": "9000000001",
                "clinic": "Paloura Chowk",
                "date": "2026-12-29",
                "time": "6:30 PM",
                "concern": "Hair fall or scalp concern",
                "source": "derma_dew",
                "whatsappPrepared": True,
                "consent": True,
            }
            first = self.client.post(
                "/__appointment-request/submit/",
                data=json.dumps(payload),
                content_type="application/json",
            )
            self.assertEqual(first.status_code, 201)
            d1 = first.json()
            self.assertEqual(d1["status"], "pending")
            self.assertFalse(d1["confirmed"])
            self.assertFalse(d1["duplicatePrevented"])
            self.assertTrue(d1["referenceCode"].startswith("AST-"))

            # Duplicate within 24h returns existing reference without duplicating row
            second = self.client.post(
                "/__appointment-request/submit/",
                data=json.dumps(payload),
                content_type="application/json",
            )
            self.assertEqual(second.status_code, 200)
            d2 = second.json()
            self.assertTrue(d2["duplicatePrevented"])
            self.assertEqual(d2["referenceCode"], d1["referenceCode"])
            self.assertEqual(AppointmentRequest.objects.count(), 1)

            rec = AppointmentRequest.objects.first()
            self.assertEqual(rec.whatsapp_handoff_status, "prepared_by_patient")
            self.assertEqual(rec.status, "pending")
            self.assertEqual(AppointmentAuditEvent.objects.filter(appointment_request=rec).count(), 1)

    def test_dashboard_rbac_workflow_audit_and_retention_purge(self):
        # Unauthenticated blocked
        self.assertIn(self.client.get("/admin/reception-requests/").status_code, {302, 403})

        # Staff without view_appointmentrequest gets 403
        self.client.force_login(self.no_perm_staff)
        self.assertEqual(self.client.get("/admin/reception-requests/").status_code, 403)

        # Create synthetic request
        req = AppointmentRequest.objects.create(
            requester_name="Meera Synthetic",
            requester_mobile="9000000002",
            branch_slug="karan-nagar",
            preferred_time="11:30 AM",
            consent_recorded=True,
            source="website_form",
        )

        # Read-only viewer can view, cannot mutate
        self.client.force_login(self.viewer)
        r_view = self.client.get("/admin/reception-requests/?branch=karan-nagar")
        self.assertEqual(r_view.status_code, 200)
        self.assertContains(r_view, req.reference_code)
        r_forbid = self.client.post(
            "/admin/reception-requests/",
            {"action": "update_status", "request_id": req.pk, "status": "confirmed"},
        )
        self.assertEqual(r_forbid.status_code, 403)

        # Authorised admin confirms & adds restricted note -> immutable audit event created
        self.client.force_login(self.admin)
        r_ok = self.client.post(
            "/admin/reception-requests/",
            {
                "action": "update_status",
                "request_id": req.pk,
                "status": "confirmed",
                "staff_notes": "Confirmed by reception call (synthetic QA).",
            },
        )
        self.assertEqual(r_ok.status_code, 302)
        req.refresh_from_db()
        self.assertEqual(req.status, "confirmed")
        self.assertEqual(req.staff_notes, "Confirmed by reception call (synthetic QA).")
        self.assertTrue(
            AppointmentAuditEvent.objects.filter(
                appointment_request=req, from_status="pending", to_status="confirmed"
            ).exists()
        )

        # Retention purge removes expired requests ONLY
        expired = AppointmentRequest.objects.create(
            requester_name="Old Synthetic",
            requester_mobile="9000000003",
            branch_slug="paloura",
            consent_recorded=True,
            retention_expires_at=timezone.now() - timedelta(days=1),
        )
        r_purge = self.client.post("/admin/reception-requests/", {"action": "purge_expired"})
        self.assertEqual(r_purge.status_code, 302)
        self.assertFalse(AppointmentRequest.objects.filter(pk=expired.pk).exists())
        self.assertTrue(AppointmentRequest.objects.filter(pk=req.pk).exists())
