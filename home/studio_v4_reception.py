"""Phase 7.3 — Private Authenticated Reception Dashboard & Shared Gated Request Intake.

Security & Privacy Contract:
- Dashboard (/admin/reception-requests/) strictly requires Wagtail admin auth +
  explicit `home.view_appointmentrequest` permission.
- Mutations require `home.confirm_appointmentrequest` (or superuser) and log an
  immutable AppointmentAuditEvent.
- Retention purge requires `home.purge_appointmentrequest` (or superuser).
- Public intake endpoint (/__appointment-request/submit/) is strictly gated OFF by
  default (`AASTHA_ENABLE_RECEPTION_CAPTURE=False`) -> 404 unless explicitly enabled
  in isolated local/staging testing or after owner privacy approval.
- A WhatsApp handoff NEVER confirms an appointment automatically.
"""

from __future__ import annotations

import json
import re
from datetime import date, timedelta

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import permission_required
from django.http import Http404, HttpResponseForbidden, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from wagtail.admin.auth import require_admin_access

from home.models import (
    APPOINTMENT_BRANCH_CHOICES,
    APPOINTMENT_STATUS_CHOICES,
    AppointmentAuditEvent,
    AppointmentRequest,
    Doctor,
    compute_appointment_fingerprint,
)

VALID_STATUSES = {code for code, _ in APPOINTMENT_STATUS_CHOICES}
VALID_BRANCHES = {code for code, _ in APPOINTMENT_BRANCH_CHOICES}


def reception_capture_enabled() -> bool:
    return bool(getattr(settings, "AASTHA_ENABLE_RECEPTION_CAPTURE", False))


def _normalise_branch_slug(raw: str) -> str:
    low = str(raw or "").strip().lower()
    if "karan" in low or "amphalla" in low:
        return "karan-nagar"
    if "paloura" in low:
        return "paloura"
    return "no-preference"


@csrf_exempt
def submit_appointment_request(request):
    """Shared local/staging request intake for /book-appointment/ and Derma Dew.

    Always requires explicit consent, prevents duplicates within 24 hours, creates a
    `pending` record (NEVER confirmed), and remains 404 unless AASTHA_ENABLE_RECEPTION_CAPTURE=True.
    """
    if not reception_capture_enabled():
        raise Http404
    if request.method != "POST":
        return JsonResponse({"error": "method_not_allowed"}, status=405)

    try:
        data = json.loads(request.body.decode("utf-8")) if request.body else {}
    except (ValueError, UnicodeDecodeError):
        return JsonResponse({"error": "invalid_json"}, status=400)

    if not data.get("consent"):
        return JsonResponse({"error": "explicit_consent_required"}, status=400)

    name = str(data.get("name") or "").strip()[:120]
    mobile = re.sub(r"\D", "", str(data.get("mobile") or ""))[-10:]
    if len(name) < 2 or not re.fullmatch(r"\d{10}", mobile):
        return JsonResponse({"error": "invalid_contact_details"}, status=400)

    branch_slug = _normalise_branch_slug(data.get("clinic") or data.get("branch"))
    preferred_time = str(data.get("time") or "Any available time").strip()[:60]
    concern_category = str(data.get("concern") or "").strip()[:100]
    source = str(data.get("source") or "website_form").strip()
    if source not in {"website_form", "derma_dew"}:
        source = "website_form"

    preferred_date = None
    raw_date = str(data.get("date") or "").strip()
    if raw_date:
        try:
            preferred_date = date.fromisoformat(raw_date)
        except ValueError:
            return JsonResponse({"error": "invalid_date"}, status=400)

    wa_status = (
        "prepared_by_patient"
        if data.get("whatsappPrepared")
        else "not_opened"
    )

    fingerprint = compute_appointment_fingerprint(branch_slug, mobile, preferred_date, preferred_time)
    cutoff = timezone.now() - timedelta(hours=24)
    duplicate = (
        AppointmentRequest.objects.filter(
            dedupe_fingerprint=fingerprint,
            created_at__gte=cutoff,
            status__in={"pending", "reviewed", "confirmed", "rescheduled"},
        )
        .order_by("-created_at")
        .first()
    )
    if duplicate:
        return JsonResponse({
            "referenceCode": duplicate.reference_code,
            "status": duplicate.status,
            "duplicatePrevented": True,
            "confirmed": False,
            "message": "An active appointment request with these details was already recorded; reception will confirm availability.",
        })

    default_doctor = Doctor.objects.filter(is_active=True, live=True).order_by("sort_order").first()
    req_obj = AppointmentRequest.objects.create(
        status="pending",
        branch_slug=branch_slug,
        preferred_date=preferred_date,
        preferred_time=preferred_time,
        doctor=default_doctor,
        requester_name=name,
        requester_mobile=mobile,
        concern_category=concern_category,
        source=source,
        whatsapp_handoff_status=wa_status,
        consent_recorded=True,
        consent_timestamp=timezone.now(),
        dedupe_fingerprint=fingerprint,
    )
    AppointmentAuditEvent.objects.create(
        appointment_request=req_obj,
        actor=None,
        actor_username="patient_request_intake",
        action="created",
        from_status="",
        to_status="pending",
        note=f"Source: {source}; WhatsApp: {wa_status} (not confirmed)",
    )
    resp = JsonResponse({
        "referenceCode": req_obj.reference_code,
        "status": req_obj.status,
        "duplicatePrevented": False,
        "confirmed": False,
        "message": "Request recorded as pending; it is confirmed only after reception contacts you.",
    }, status=201)
    resp["Cache-Control"] = "no-store"
    resp["X-Robots-Tag"] = "noindex, nofollow"
    return resp


@require_admin_access
def reception_dashboard_view(request):
    if not (request.user.is_superuser or request.user.has_perm("home.view_appointmentrequest")):
        return HttpResponseForbidden("You do not have permission to view reception requests.")

    can_manage = request.user.is_superuser or request.user.has_perm("home.confirm_appointmentrequest")
    can_purge = request.user.is_superuser or request.user.has_perm("home.purge_appointmentrequest")

    if request.method == "POST":
        action = request.POST.get("action", "")
        if action == "purge_expired":
            if not can_purge:
                return HttpResponseForbidden("Purge permission required.")
            expired_qs = AppointmentRequest.objects.filter(retention_expires_at__lte=timezone.now())
            deleted_count = expired_qs.count()
            expired_qs.delete()
            messages.success(request, f"Purged {deleted_count} expired appointment request(s).")
            return redirect("aastha_reception_dashboard")

        if not can_manage:
            return HttpResponseForbidden("Confirmation/management permission required.")

        req_id = request.POST.get("request_id")
        obj = get_object_or_404(AppointmentRequest, pk=req_id)
        old_status = obj.status

        if action == "update_status":
            new_status = request.POST.get("status", "").strip()
            note = str(request.POST.get("staff_notes", "")).strip()[:1000]
            new_date_raw = str(request.POST.get("preferred_date", "")).strip()
            new_time = str(request.POST.get("preferred_time", "")).strip()[:60]
            if new_status in VALID_STATUSES:
                obj.status = new_status
            if note or "staff_notes" in request.POST:
                obj.staff_notes = note
            if new_date_raw:
                try:
                    obj.preferred_date = date.fromisoformat(new_date_raw)
                except ValueError:
                    pass
            if new_time:
                obj.preferred_time = new_time
            obj.save()
            AppointmentAuditEvent.objects.create(
                appointment_request=obj,
                actor=request.user,
                actor_username=request.user.get_username(),
                action="rescheduled" if obj.status == "rescheduled" else "status_changed",
                from_status=old_status,
                to_status=obj.status,
                note=(note[:240] or f"Updated to {obj.status}"),
            )
            messages.success(request, f"Updated {obj.reference_code} to {obj.get_status_display()}.")
        return redirect("aastha_reception_dashboard")

    qs = AppointmentRequest.objects.select_related("doctor").prefetch_related("audit_events")
    branch_filter = request.GET.get("branch", "").strip()
    status_filter = request.GET.get("status", "").strip()
    date_filter = request.GET.get("date", "").strip()
    doctor_filter = request.GET.get("doctor", "").strip()

    if branch_filter in VALID_BRANCHES:
        qs = qs.filter(branch_slug=branch_filter)
    if status_filter in VALID_STATUSES:
        qs = qs.filter(status=status_filter)
    if date_filter:
        try:
            qs = qs.filter(preferred_date=date.fromisoformat(date_filter))
        except ValueError:
            pass
    if doctor_filter.isdigit():
        qs = qs.filter(doctor_id=int(doctor_filter))

    all_qs = AppointmentRequest.objects.all()
    counts = {
        "total": all_qs.count(),
        "pending": all_qs.filter(status="pending").count(),
        "confirmed": all_qs.filter(status="confirmed").count(),
        "karan_nagar": all_qs.filter(branch_slug="karan-nagar").count(),
        "paloura": all_qs.filter(branch_slug="paloura").count(),
        "expired": all_qs.filter(retention_expires_at__lte=timezone.now()).count(),
    }

    return render(
        request,
        "home/admin/reception_dashboard.html",
        {
            "requests_list": qs[:100],
            "counts": counts,
            "doctors": Doctor.objects.filter(is_active=True).order_by("name"),
            "branch_choices": APPOINTMENT_BRANCH_CHOICES,
            "status_choices": APPOINTMENT_STATUS_CHOICES,
            "filters": {
                "branch": branch_filter,
                "status": status_filter,
                "date": date_filter,
                "doctor": doctor_filter,
            },
            "can_manage": can_manage,
            "can_purge": can_purge,
            "capture_enabled": reception_capture_enabled(),
        },
    )
