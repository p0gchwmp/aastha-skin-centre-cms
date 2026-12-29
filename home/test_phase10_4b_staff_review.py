"""Phase 10.4B — Private Hosted Staff Review, Auth, Admin Lock, Feedback & Disposable DB Tests."""

from __future__ import annotations

import base64
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import CommandError
from django.http import HttpResponse
from django.test import Client, RequestFactory, TestCase, override_settings

from home.middleware import StagingAccessRestrictionMiddleware
from home.models import StaffReviewFeedback
from home.studio_v4_staff_feedback import (
    detect_pii_violation,
    import_portable_feedback_records,
)


def _basic_header(user: str, password: str) -> str:
    token = base64.b64encode(f"{user}:{password}".encode("utf-8")).decode("ascii")
    return f"Basic {token}"


class Phase104BStaffReviewTests(TestCase):
    def test_production_defaults_keep_staff_review_and_feedback_strictly_off(self):
        resp = self.client.post(
            "/__staff-review/feedback/",
            data=json.dumps({"category": "content_correction", "summary": "Test", "details": "Test details"}),
            content_type="application/json",
        )
        self.assertEqual(resp.status_code, 404)

    @override_settings(
        AASTHA_STAFF_REVIEW_MODE=True,
        STAGING_BASIC_AUTH_USER="",
        STAGING_BASIC_AUTH_PASSWORD="",
    )
    def test_staff_review_mode_fails_closed_when_basic_auth_missing(self):
        mw = StagingAccessRestrictionMiddleware(lambda r: HttpResponse("ok"))
        blocked = mw(RequestFactory().get("/"))
        self.assertEqual(blocked.status_code, 503)
        self.assertEqual(blocked["X-Robots-Tag"], "noindex, nofollow")

        # Healthz stays open for Render probes
        health = mw(RequestFactory().get("/healthz/"))
        self.assertEqual(health.status_code, 200)

    @override_settings(
        AASTHA_STAFF_REVIEW_MODE=True,
        AASTHA_STAFF_REVIEW_LOCK_ADMIN=True,
        STAGING_BASIC_AUTH_USER="clinic-staff",
        STAGING_BASIC_AUTH_PASSWORD="strong-review-password-2026",
    )
    def test_basic_auth_gates_pages_apis_private_assets_and_locks_admin_for_reviewers(self):
        mw = StagingAccessRestrictionMiddleware(lambda r: HttpResponse("ok"))

        # Unauthenticated requests to pages, APIs, private assets & robots all get 401
        for path in (
            "/",
            "/treatments/laser-hair-reduction/",
            "/__derma-dew/index.json",
            "/__staff-review/feedback/",
            "/assets/images/studio-v4-avatar/dew.webp",
            "/assets/images/studio-v4-contextual/acne-cheek-macro-640.webp",
            "/robots.txt",
        ):
            r = mw(RequestFactory().get(path))
            self.assertEqual(r.status_code, 401, f"Expected 401 for unauthenticated {path}")
            self.assertEqual(r["X-Robots-Tag"], "noindex, nofollow")

        # Authenticated normal pages pass
        auth = _basic_header("clinic-staff", "strong-review-password-2026")
        ok = mw(RequestFactory().get("/", HTTP_AUTHORIZATION=auth))
        self.assertEqual(ok.status_code, 200)

        # Authenticated /admin/ and /django-admin/ are locked (403) for ordinary reviewers
        for admin_path in ("/admin/", "/admin/login/", "/django-admin/"):
            locked = mw(RequestFactory().get(admin_path, HTTP_AUTHORIZATION=auth))
            self.assertEqual(locked.status_code, 403, f"Expected 403 for locked {admin_path}")
            self.assertEqual(locked["X-Robots-Tag"], "noindex, nofollow")

        # /healthz/ stays open with noindex
        health = self.client.get("/healthz/")
        self.assertEqual(health.status_code, 200)
        self.assertEqual(health["X-Robots-Tag"], "noindex, nofollow")

    def test_pii_guardrail_blocks_patient_data_but_allows_public_clinic_numbers(self):
        self.assertIsNotNone(detect_pii_violation("Patient mobile 9876543210 called"))
        self.assertIsNotNone(detect_pii_violation("Email patient.test@example.com"))
        self.assertIsNotNone(detect_pii_violation("Aadhaar 1234 5678 9012"))
        self.assertIsNotNone(detect_pii_violation("Patient record UHID 4421"))
        # Clinic's own published public phone numbers may be cited in wording checks
        self.assertIsNone(detect_pii_violation("Please check the Karan Nagar phone 97966 76541 formatting"))
        self.assertIsNone(detect_pii_violation("Please verify WhatsApp 7006613362 wording on Paloura page"))

    @override_settings(
        AASTHA_STAFF_REVIEW_MODE=True,
        AASTHA_STAFF_REVIEW_FEEDBACK=True,
        AASTHA_STAFF_REVIEW_RELEASE_ID="cff3ae85f0c9",
    )
    def test_staff_feedback_submission_separates_medical_and_design_tracks_and_returns_portable_report(self):
        # 1. Medical correction -> medical_approval track
        med_resp = self.client.post(
            "/__staff-review/feedback/",
            data=json.dumps({
                "category": "medical_correction",
                "reviewerName": "Dr. Cheena Langer",
                "summary": "Clarify patch-test note on laser hair reduction",
                "details": "Add one line noting patch test suitability is assessed in clinic.",
                "pageUrl": "https://aastha-editorial-cms-staging.onrender.com/treatments/laser-hair-reduction/",
                "pageTitle": "Laser Hair Reduction in Jammu",
                "deviceSummary": "iPhone (390x844)",
                "viewportWidth": 390,
                "viewportHeight": 844,
                "hasScreenshotAttached": True,
            }),
            content_type="application/json",
        )
        self.assertEqual(med_resp.status_code, 201)
        med_data = med_resp.json()
        self.assertTrue(med_data["ok"])
        self.assertEqual(med_data["reviewTrack"], "medical_approval")
        self.assertIn("Medical Content Approval", med_data["copyableMarkdown"])
        self.assertIn("cff3ae85f0c9", med_data["copyableMarkdown"])
        self.assertEqual(med_data["exportRecord"]["schemaVersion"], "aastha-staff-feedback-v1")

        # 2. Design feedback -> editorial_design track
        des_resp = self.client.post(
            "/__staff-review/feedback/",
            data=json.dumps({
                "category": "design_formatting",
                "summary": "Button wrap on narrow Android screen",
                "details": "Book button wraps onto two lines at 360px width.",
                "pageUrl": "https://aastha-editorial-cms-staging.onrender.com/locations/paloura/",
                "deviceSummary": "Android Phone (360x800)",
                "viewportWidth": 360,
                "viewportHeight": 800,
            }),
            content_type="application/json",
        )
        self.assertEqual(des_resp.status_code, 201)
        self.assertEqual(des_resp.json()["reviewTrack"], "editorial_design")

        # 3. PII submission blocked with 400
        pii_resp = self.client.post(
            "/__staff-review/feedback/",
            data=json.dumps({
                "category": "content_correction",
                "summary": "Call back Mr Sharma",
                "details": "Please ring 9876543210 regarding report.",
                "pageUrl": "https://aastha-editorial-cms-staging.onrender.com/",
            }),
            content_type="application/json",
        )
        self.assertEqual(pii_resp.status_code, 400)
        self.assertEqual(pii_resp.json()["error"], "pii_blocked")

        # 4. Portable JSON import deduplicates existing records and imports new ones
        created, skipped = import_portable_feedback_records(
            json.dumps([
                med_data["exportRecord"],
                {
                    "referenceCode": "FB-20261229-IMPORT",
                    "category": "missing_info",
                    "summary": "Add parking landmark near Amphalla Chowk",
                    "details": "Helpful for patients coming from Udhampur highway.",
                    "pageUrl": "https://aastha-editorial-cms-staging.onrender.com/locations/karan-nagar/",
                    "releaseId": "cff3ae85f0c9",
                },
            ])
        )
        self.assertEqual(created, 1)
        self.assertEqual(skipped, 1)
        self.assertEqual(StaffReviewFeedback.objects.count(), 3)

    def test_consolidated_wagtail_register_workflow_statuses_and_export(self):
        User = get_user_model()
        admin = User.objects.create_superuser("stageadmin", "stage@example.invalid", "StrongPass!2026")
        entry = StaffReviewFeedback.objects.create(
            reference_code="FB-20261229-TEST",
            category="medical_correction",
            page_url="https://aastha-editorial-cms-staging.onrender.com/treatments/acne-treatment/",
            page_path="/treatments/acne-treatment/",
            summary="Confirm retinoid pregnancy note",
            details="Ensure wording clearly recommends physician guidance.",
            release_id="cff3ae85f0c9",
        )
        self.assertEqual(entry.review_track, "medical_approval")

        client = Client()
        client.force_login(admin)
        get_resp = client.get("/admin/staff-feedback-register/")
        self.assertEqual(get_resp.status_code, 200)
        self.assertContains(get_resp, "FB-20261229-TEST")
        self.assertContains(get_resp, "Medical Content Approval")

        # Advance through all register statuses cleanly
        for target_status in ("under_review", "approved", "fixed", "rejected"):
            post_resp = client.post(
                "/admin/staff-feedback-register/",
                {
                    "action": "update_status",
                    "entry_id": str(entry.pk),
                    "status": target_status,
                    "resolution_note": f"Reviewed as {target_status}",
                },
            )
            self.assertEqual(post_resp.status_code, 302)
            entry.refresh_from_db()
            self.assertEqual(entry.status, target_status)

        md_resp = client.get("/admin/staff-feedback-register/?export=markdown")
        self.assertEqual(md_resp.status_code, 200)
        self.assertIn("FB-20261229-TEST", md_resp.content.decode("utf-8"))

    def test_disposable_staging_db_command_requires_explicit_env_guard(self):
        with self.assertRaises(CommandError):
            call_command("prepare_disposable_staging_db")
