"""Consultation Summary, Sensitive Medical Privacy Firewall & Restricted Doctor Handoff Tests."""

from __future__ import annotations

import json
from unittest.mock import MagicMock, patch

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.test import TestCase, override_settings

from home.models import AppointmentAuditEvent, AppointmentRequest, DoctorClinicalHandoff
from home.studio_v4_dew_ai import inspect_privacy_and_clinical_safety


@override_settings(
    STUDIO_V4_RELEASE=True,
    STUDIO_V4_DERMA_DEW=True,
    STUDIO_V4_CREATIVE_REVIEW=True,
    ROOT_URLCONF="aastha_cms.urls",
    ALLOWED_HOSTS=["testserver", "127.0.0.1", "localhost"],
)
class ConsultationSummaryAndDoctorHandoffTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.receptionist = User.objects.create_user(
            "rx_staff", "rx@example.invalid", "StrongPass!123", is_staff=True
        )
        self.doctor = User.objects.create_user(
            "dr_cheena_qa", "doctor@example.invalid", "StrongPass!123", is_staff=True
        )

        wagtail_access = Permission.objects.get(codename="access_admin")
        rx_view = Permission.objects.get(codename="view_appointmentrequest")
        rx_confirm = Permission.objects.get(codename="confirm_appointmentrequest")
        doc_view = Permission.objects.get(codename="view_doctor_clinical_handoff")
        doc_review = Permission.objects.get(codename="review_doctor_clinical_handoff")

        self.receptionist.user_permissions.add(wagtail_access, rx_view, rx_confirm)
        self.doctor.user_permissions.add(wagtail_access, rx_view, doc_view, doc_review)

    def test_sensitive_medical_disclosures_never_reach_external_ai(self):
        """HIV, hepatitis, pregnancy, cancer/chemo, immunosuppression MUST stay strictly local."""
        samples = [
            "I am HIV positive and have a persistent facial rash",
            "I am on ART medication and want acne care",
            "I have hepatitis B and hair fall",
            "I am pregnant and have melasma",
            "I am immunocompromised after transplant",
        ]
        mock_provider = MagicMock()
        mock_provider.name = "mock-cloudflare"
        for text in samples:
            verdict = inspect_privacy_and_clinical_safety(text)
            self.assertFalse(verdict["allow_external"], f"Should block external AI for: {text}")
            self.assertEqual(verdict["reason"], "sensitive_medical_condition_local_only")

            with patch("home.studio_v4_dew_ai.get_active_provider", return_value=mock_provider):
                resp = self.client.post(
                    "/__derma-dew/chat/",
                    data=json.dumps({"query": text, "lang": "en-IN"}),
                    content_type="application/json",
                )
            self.assertEqual(resp.status_code, 200)
            data = resp.json()
            self.assertTrue(data["fallbackToLocal"])
            self.assertFalse(data["externalTransmitted"])
        mock_provider.chat.assert_not_called()

    def test_llm_false_forwarding_claim_is_sanitised(self):
        """External LLM MUST NOT falsely claim it will forward concerns directly to Dr. Cheena."""
        fake_res = {
            "content": json.dumps({
                "reply": "I will forward your concerns directly to Dr. Cheena Langer right now. See you soon!",
                "mood": "happy",
                "cardUrls": ["/book-appointment/"],
                "suggestBooking": True,
                "action": None,
            }),
            "model": "@cf/openai/gpt-oss-20b",
            "prompt_tokens": 50,
            "completion_tokens": 25,
            "neurons": 0.5,
        }

        class FakeProvider:
            name = "mock-cloudflare"
            def model_id(self):
                return "@cf/openai/gpt-oss-20b"
            def chat(self, messages, timeout_s):
                return fake_res

        with patch("home.studio_v4_dew_ai.get_active_provider", return_value=FakeProvider()):
            resp = self.client.post(
                "/__derma-dew/chat/",
                data=json.dumps({"query": "Tell me about clinic hours", "lang": "en-IN"}),
                content_type="application/json",
            )
        self.assertEqual(resp.status_code, 200)
        reply = resp.json()["reply"]
        self.assertNotIn("will forward your concerns directly", reply.lower())
        self.assertIn("cannot forward", reply.lower())

    def test_sensitive_note_requires_separate_consent_and_is_minimized_from_reception(self):
        """Complete lifecycle: separate consent enforced -> reception minimized -> doctor 403/200 RBAC -> doctor_reviewed."""
        # 1. Production default OFF gate stays 404
        with override_settings(AASTHA_ENABLE_RECEPTION_CAPTURE=False):
            r_off = self.client.post(
                "/__appointment-request/submit/",
                data=json.dumps({"name": "Rohan Synthetic", "mobile": "9000000011", "clinic": "Karan Nagar", "consent": True}),
                content_type="application/json",
            )
            self.assertEqual(r_off.status_code, 404)

        # 2. Isolated QA capture ON
        with override_settings(AASTHA_ENABLE_RECEPTION_CAPTURE=True):
            # Missing separate sensitive consent -> 400 rejected!
            bad = self.client.post(
                "/__appointment-request/submit/",
                data=json.dumps({
                    "name": "Rohan Synthetic",
                    "mobile": "9000000011",
                    "clinic": "Karan Nagar",
                    "date": "2026-12-30",
                    "time": "11:30 AM",
                    "concern": "Acne or pimples",
                    "consent": True,
                    "consultationSummary": {
                        "patientApproved": True,
                        "primaryReason": "Persistent facial rash",
                        "symptomsAndDuration": "3 months on cheeks",
                        "priorTreatments": "Tried OTC face wash",
                        "sensitiveClinicalNote": "Synthetic HIV-positive ART note",
                        "sensitiveClinicalConsent": False,
                    },
                }),
                content_type="application/json",
            )
            self.assertEqual(bad.status_code, 400)
            self.assertEqual(bad.json()["error"], "separate_sensitive_consent_required")
            self.assertEqual(AppointmentRequest.objects.count(), 0)

            # Valid submission with separate informed consent -> 201 received_request (NOT doctor_reviewed or confirmed!)
            good = self.client.post(
                "/__appointment-request/submit/",
                data=json.dumps({
                    "name": "Rohan Synthetic",
                    "mobile": "9000000011",
                    "clinic": "Karan Nagar",
                    "date": "2026-12-30",
                    "time": "11:30 AM",
                    "concern": "Acne or pimples",
                    "source": "derma_dew",
                    "whatsappPrepared": True,
                    "consent": True,
                    "consultationSummary": {
                        "patientApproved": True,
                        "primaryReason": "Persistent facial rash",
                        "symptomsAndDuration": "3 months on cheeks",
                        "priorTreatments": "Tried OTC salicylic cleanser",
                        "questionsForDoctor": "Safe options with my current regimen?",
                        "sensitiveClinicalNote": "Synthetic HIV-positive ART note",
                        "sensitiveClinicalConsent": True,
                    },
                }),
                content_type="application/json",
            )
            self.assertEqual(good.status_code, 201)
            payload = good.json()
            self.assertEqual(payload["deliveryStatus"], "received_request")
            self.assertTrue(payload["doctorHandoffReceived"])
            self.assertEqual(payload["doctorHandoffStatus"], "received_request")
            self.assertFalse(payload["confirmed"])

            # Audit log MUST NOT contain sensitive clinical note
            audit_notes = " ".join(AppointmentAuditEvent.objects.values_list("note", flat=True))
            self.assertNotIn("HIV", audit_notes)
            self.assertNotIn("ART", audit_notes)

            # 3. Receptionist sees logistics + non-revealing badge ONLY — ZERO sensitive clinical text!
            self.client.force_login(self.receptionist)
            rx_resp = self.client.get("/admin/reception-requests/")
            self.assertEqual(rx_resp.status_code, 200)
            self.assertContains(rx_resp, payload["referenceCode"])
            self.assertContains(rx_resp, "Doctor clinical summary attached (restricted")
            self.assertNotContains(rx_resp, "Synthetic HIV-positive ART note")
            self.assertNotContains(rx_resp, "HIV")
            self.assertNotContains(rx_resp, "3 months on cheeks")

            # Receptionist blocked (403) from restricted doctor clinical handoff desk!
            rx_doc_resp = self.client.get("/admin/doctor-handoff/")
            self.assertEqual(rx_doc_resp.status_code, 403)

            # 4. Authorized doctor views summary & marks doctor_reviewed!
            self.client.force_login(self.doctor)
            doc_resp = self.client.get("/admin/doctor-handoff/")
            self.assertEqual(doc_resp.status_code, 200)
            self.assertContains(doc_resp, payload["referenceCode"])
            self.assertContains(doc_resp, "Persistent facial rash")
            self.assertContains(doc_resp, "3 months on cheeks")
            self.assertContains(doc_resp, "Synthetic HIV-positive ART note")

            handoff = DoctorClinicalHandoff.objects.first()
            review_post = self.client.post(
                "/admin/doctor-handoff/",
                {"handoff_id": handoff.pk, "doctor_review_note": "Reviewed prior to Karan Nagar OPD."},
            )
            self.assertEqual(review_post.status_code, 302)
            handoff.refresh_from_db()
            self.assertEqual(handoff.delivery_status, "doctor_reviewed")
            self.assertEqual(handoff.doctor_reviewed_by, self.doctor)
            self.assertIsNotNone(handoff.doctor_reviewed_at)
            self.assertTrue(
                AppointmentAuditEvent.objects.filter(
                    appointment_request=handoff.appointment_request,
                    action="doctor_reviewed",
                    to_status="doctor_reviewed",
                ).exists()
            )
