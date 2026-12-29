from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ("home", "0015_phase10_1a_localities_regional_idempotency"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="DoctorClinicalHandoff",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("primary_reason", models.CharField(blank=True, max_length=200)),
                ("symptoms_and_duration", models.TextField(blank=True)),
                ("prior_treatments", models.TextField(blank=True)),
                ("questions_for_doctor", models.TextField(blank=True)),
                ("patient_summary_approved", models.BooleanField(default=False)),
                ("has_sensitive_disclosure", models.BooleanField(db_index=True, default=False)),
                (
                    "sensitive_clinical_note",
                    models.TextField(
                        blank=True,
                        help_text="Restricted doctor-only note. NEVER shown to reception staff or logged in audit trails.",
                    ),
                ),
                ("sensitive_consent_recorded", models.BooleanField(default=False)),
                ("sensitive_consent_timestamp", models.DateTimeField(blank=True, null=True)),
                (
                    "delivery_status",
                    models.CharField(
                        choices=[
                            ("prepared_draft", "Prepared draft (on device only)"),
                            ("submitted_request", "Submitted request"),
                            ("received_request", "Received request (awaiting physician review)"),
                            ("doctor_reviewed", "Doctor reviewed"),
                        ],
                        db_index=True,
                        default="received_request",
                        max_length=24,
                    ),
                ),
                ("doctor_reviewed_at", models.DateTimeField(blank=True, null=True)),
                ("doctor_review_note", models.TextField(blank=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                (
                    "appointment_request",
                    models.OneToOneField(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="doctor_handoff",
                        to="home.appointmentrequest",
                    ),
                ),
                (
                    "doctor_reviewed_by",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="reviewed_clinical_handoffs",
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
            ],
            options={
                "ordering": ["-created_at"],
                "permissions": [
                    ("view_doctor_clinical_handoff", "Can view restricted doctor clinical handoffs"),
                    ("review_doctor_clinical_handoff", "Can mark restricted doctor clinical handoffs as doctor-reviewed"),
                ],
            },
        ),
    ]
