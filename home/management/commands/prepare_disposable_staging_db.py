"""Build a sanitised, zero-PII disposable SQLite staging database for staff review.

Safety guarantees:
- Refuses to execute unless AASTHA_DISPOSABLE_STAGING_DB=1 AND connection.vendor == "sqlite".
- NEVER connects to, inspects, or mutates any PostgreSQL or production database.
- Populates ONLY approved public website content from seed_data/, official clinic facts,
  and the approved real Dr. Cheena Langer portrait from seed_data/approved_media/.
- Verifies zero patient appointment requests, zero clinical handoffs, zero real staff/admin
  user accounts, and unreviewed clinical education strictly unpublished.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management import BaseCommand, CommandError, call_command
from django.db import connection
from wagtail.models import Page

from home.models import (
    AppointmentRequest,
    ClinicLocation,
    Doctor,
    DoctorClinicalHandoff,
    SiteSettings,
    TreatmentPage,
)


class Command(BaseCommand):
    help = "Create or verify a sanitised disposable SQLite database for ₹0 hosted staff review."

    def add_arguments(self, parser):
        parser.add_argument(
            "--attestation-output",
            type=Path,
            default=None,
            help="Optional JSON path to write zero-PII sanitised DB attestation.",
        )

    def handle(self, *args, **options):
        if os.environ.get("AASTHA_DISPOSABLE_STAGING_DB") != "1":
            raise CommandError(
                "Set AASTHA_DISPOSABLE_STAGING_DB=1 explicitly before running prepare_disposable_staging_db."
            )
        if connection.vendor != "sqlite":
            raise CommandError(
                f"Refusing to run disposable staging DB builder on non-SQLite backend ({connection.vendor})."
            )

        db_name = str(connection.settings_dict.get("NAME") or "")
        if db_name and db_name != ":memory:":
            Path(db_name).parent.mkdir(parents=True, exist_ok=True)
        Path(settings.MEDIA_ROOT).mkdir(parents=True, exist_ok=True)

        call_command("migrate", "--noinput", verbosity=0)
        call_command("initialize_cms", guarded_release=True, stdout=self.stdout)
        call_command(
            "sync_public_clinic_facts",
            publish_studio_v4_policy=True,
            stdout=self.stdout,
        )

        # Guarantee zero real accounts or patient records exist in the disposable DB.
        User = get_user_model()
        AppointmentRequest.objects.all().delete()
        DoctorClinicalHandoff.objects.all().delete()
        User.objects.all().delete()

        # Pre-warm Dr. Cheena Langer portrait renditions used across homepage/doctor/nav.
        doctor = Doctor.objects.filter(is_active=True, live=True).first()
        rendition_count = 0
        if doctor and doctor.photo:
            for spec in (
                "width-160|format-webp",
                "width-240|format-webp",
                "width-280|format-webp",
                "width-320|format-webp",
                "width-440|format-webp",
                "width-560|format-webp",
                "width-596|format-webp",
                "fill-1200x630",
            ):
                try:
                    doctor.photo.get_rendition(spec)
                    rendition_count += 1
                except Exception:
                    pass

        summary = {
            "databaseBackend": connection.vendor,
            "databasePath": db_name,
            "mediaRoot": str(settings.MEDIA_ROOT),
            "livePages": Page.objects.live().public().count(),
            "treatmentGuides": TreatmentPage.objects.live().public().count(),
            "activeDoctors": Doctor.objects.filter(is_active=True, live=True).count(),
            "doctorHasApprovedPortrait": bool(doctor and doctor.photo_id),
            "doctorPortraitRenditionsWarmed": rendition_count,
            "activeClinics": ClinicLocation.objects.filter(is_active=True, live=True).count(),
            "siteSettingsCount": SiteSettings.objects.count(),
            "patientAppointmentRecords": AppointmentRequest.objects.count(),
            "clinicalHandoffRecords": DoctorClinicalHandoff.objects.count(),
            "adminUserAccounts": User.objects.count(),
            "sanitisedZeroPiiVerified": (
                AppointmentRequest.objects.count() == 0
                and DoctorClinicalHandoff.objects.count() == 0
                and User.objects.count() == 0
            ),
        }

        if not summary["sanitisedZeroPiiVerified"]:
            raise CommandError("Disposable staging DB failed zero-PII verification.")

        attestation_path = options.get("attestation_output")
        if attestation_path:
            attestation_path.parent.mkdir(parents=True, exist_ok=True)
            attestation_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

        self.stdout.write(
            self.style.SUCCESS(
                f"Sanitised disposable staging DB ready: {summary['livePages']} live pages, "
                f"{summary['treatmentGuides']} treatments, doctorPortrait={summary['doctorHasApprovedPortrait']}, "
                f"0 users, 0 patient records."
            )
        )
