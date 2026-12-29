"""Phase 7.3 / 10.1 — Private Authenticated Reception Dashboard & Shared Gated Request Intake.

Security & Privacy Contract:
- Dashboard (/admin/reception-requests/) strictly requires Wagtail admin auth +
  explicit `home.view_appointmentrequest` permission.
- Optional branch-scoped groups ("Reception — Karan Nagar", "Reception — Paloura")
  restrict non-superuser receptionists to their assigned branch only.
- Mutations require `home.confirm_appointmentrequest` (or superuser) and log an
  immutable AppointmentAuditEvent.
- Retention purge requires `home.purge_appointmentrequest` (or superuser).
- Public intake endpoint (/__appointment-request/submit/) is strictly gated OFF by
  default (`AASTHA_ENABLE_RECEPTION_CAPTURE=False`) -> 404 unless explicitly enabled.
  Enforces 4 KB max payload (413), same-origin check (403), and per-IP rate limit (429).
- A WhatsApp handoff NEVER confirms an appointment automatically.
"""

from __future__ import annotations

import json
import re
import threading
import time
from collections import Counter
from datetime import date, timedelta

from django.conf import settings
from django.contrib import messages
from django.db import IntegrityError, transaction
from django.db.models import Q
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
    DoctorClinicalHandoff,
    compute_appointment_fingerprint,
)

VALID_STATUSES = {code for code, _ in APPOINTMENT_STATUS_CHOICES}
VALID_BRANCHES = {code for code, _ in APPOINTMENT_BRANCH_CHOICES}
MAX_INTAKE_BODY_BYTES = 4096

_RATE_LOCK = threading.Lock()
_IP_HITS: dict[str, list[float]] = {}


def _check_intake_rate_limit(request, max_per_min: int = 15) -> bool:
    ip = request.META.get("HTTP_X_FORWARDED_FOR", "").split(",")[0].strip() or request.META.get("REMOTE_ADDR", "local")
    now = time.monotonic()
    with _RATE_LOCK:
        recent = [t for t in _IP_HITS.get(ip, []) if now - t < 60.0]
        if len(recent) >= max_per_min:
            _IP_HITS[ip] = recent
            return False
        recent.append(now)
        _IP_HITS[ip] = recent
        return True


def reception_capture_enabled() -> bool:
    return bool(getattr(settings, "AASTHA_ENABLE_RECEPTION_CAPTURE", False))


def _normalise_branch_slug(raw: str) -> str:
    low = str(raw or "").strip().lower()
    if "karan" in low or "amphalla" in low:
        return "karan-nagar"
    if "paloura" in low:
        return "paloura"
    return "no-preference"


def _allowed_branches_for_user(user) -> set[str] | None:
    """Returns None for unrestricted access, or a set of branch slugs for branch-scoped reception groups."""
    if user.is_superuser:
        return None
    group_names = {g.lower() for g in user.groups.values_list("name", flat=True)}
    scoped: set[str] = set()
    if any("karan" in g for g in group_names):
        scoped.add("karan-nagar")
    if any("paloura" in g for g in group_names):
        scoped.add("paloura")
    return scoped if scoped else None


@csrf_exempt
def submit_appointment_request(request):
    """Shared local/staging request intake for /book-appointment/ and Derma Dew."""
    if not reception_capture_enabled():
        raise Http404
    if request.method != "POST":
        return JsonResponse({"error": "method_not_allowed"}, status=405)

    origin = request.headers.get("Origin", "")
    host = request.get_host()
    if origin and host not in origin:
        return JsonResponse({"error": "origin_mismatch"}, status=403)

    if request.body and len(request.body) > MAX_INTAKE_BODY_BYTES:
        return JsonResponse({"error": "payload_too_large"}, status=413)

    if not _check_intake_rate_limit(request):
        return JsonResponse({"error": "rate_limited"}, status=429)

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

    wa_status = "prepared_by_patient" if data.get("whatsappPrepared") else "not_opened"

    # Optional patient-approved structured consultation summary & separate sensitive doctor note
    raw_summary = data.get("consultationSummary") if isinstance(data.get("consultationSummary"), dict) else None
    summary_approved = bool(raw_summary and raw_summary.get("patientApproved"))
    primary_reason = str((raw_summary or {}).get("primaryReason") or concern_category or "").strip()[:200]
    symptoms_duration = str((raw_summary or {}).get("symptomsAndDuration") or "").strip()[:800] if summary_approved else ""
    prior_treatments = str((raw_summary or {}).get("priorTreatments") or "").strip()[:800] if summary_approved else ""
    questions_doctor = str((raw_summary or {}).get("questionsForDoctor") or "").strip()[:800] if summary_approved else ""

    raw_sensitive = str((raw_summary or {}).get("sensitiveClinicalNote") or data.get("sensitiveClinicalNote") or "").strip()[:800]
    sensitive_consent = bool((raw_summary or {}).get("sensitiveClinicalConsent") or data.get("sensitiveClinicalConsent"))
    if raw_sensitive and not sensitive_consent:
        return JsonResponse(
            {"error": "separate_sensitive_consent_required", "message": "Separate informed consent is required before attaching sensitive medical information."},
            status=400,
        )

    has_handoff_payload = bool(
        (summary_approved and any((symptoms_duration, prior_treatments, questions_doctor, primary_reason)))
        or (raw_sensitive and sensitive_consent)
    )

    raw_idem = (
        request.headers.get("Idempotency-Key")
        or data.get("idempotencyKey")
        or ""
    )
    idempotency_key = re.sub(r"[^A-Za-z0-9_:\-]", "", str(raw_idem).strip())[:80] or None

    fingerprint = compute_appointment_fingerprint(branch_slug, mobile, preferred_date, preferred_time)
    cutoff = timezone.now() - timedelta(hours=24)
    day_stamp = timezone.localdate().isoformat()
    active_dedupe_key = f"{fingerprint[:60]}:{day_stamp}"

    def _existing_response(existing_obj):
        handoff = DoctorClinicalHandoff.objects.filter(appointment_request=existing_obj).only("delivery_status").first()
        r = JsonResponse({
            "referenceCode": existing_obj.reference_code,
            "status": existing_obj.status,
            "deliveryStatus": handoff.delivery_status if handoff else "received_request",
            "doctorHandoffReceived": bool(handoff),
            "doctorHandoffStatus": handoff.delivery_status if handoff else "none",
            "duplicatePrevented": True,
            "idempotentReplay": True,
            "confirmed": False,
            "message": "An active appointment request with these details was already received; reception will confirm availability.",
        })
        r["Cache-Control"] = "no-store"
        r["X-Robots-Tag"] = "noindex, nofollow"
        return r

    # 1. Exact idempotency-key replay check (survives page refresh, retries & repeated voice commands)
    if idempotency_key:
        existing_idem = AppointmentRequest.objects.filter(idempotency_key=idempotency_key).first()
        if existing_idem:
            return _existing_response(existing_idem)

    # 2. 24-hour active dedupe-fingerprint check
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
        return _existing_response(duplicate)

    # 3. Atomic concurrency-safe creation backed by DB-level unique constraints
    default_doctor = Doctor.objects.filter(is_active=True, live=True).order_by("sort_order").first()
    try:
        with transaction.atomic():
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
                idempotency_key=idempotency_key,
                active_dedupe_key=active_dedupe_key,
            )
            handoff_obj = None
            if has_handoff_payload:
                handoff_obj = DoctorClinicalHandoff.objects.create(
                    appointment_request=req_obj,
                    primary_reason=primary_reason,
                    symptoms_and_duration=symptoms_duration,
                    prior_treatments=prior_treatments,
                    questions_for_doctor=questions_doctor,
                    patient_summary_approved=summary_approved,
                    sensitive_clinical_note=raw_sensitive if sensitive_consent else "",
                    sensitive_consent_recorded=bool(raw_sensitive and sensitive_consent),
                    delivery_status="received_request",
                )
            # STRICT PRIVACY: Audit log NEVER records clinical narratives or sensitive conditions!
            AppointmentAuditEvent.objects.create(
                appointment_request=req_obj,
                actor=None,
                actor_username="patient_request_intake",
                action="created",
                from_status="",
                to_status="pending",
                note=(
                    f"Source: {source}; WhatsApp: {wa_status}; "
                    f"Doctor clinical summary: {'received_restricted' if handoff_obj else 'none'} (not confirmed)"
                ),
            )
    except IntegrityError:
        winner = None
        if idempotency_key:
            winner = AppointmentRequest.objects.filter(idempotency_key=idempotency_key).first()
        if not winner:
            winner = (
                AppointmentRequest.objects.filter(active_dedupe_key=active_dedupe_key).first()
                or AppointmentRequest.objects.filter(dedupe_fingerprint=fingerprint).order_by("-created_at").first()
            )
        if winner:
            return _existing_response(winner)
        return JsonResponse({"error": "concurrent_duplicate_conflict"}, status=409)

    resp = JsonResponse({
        "referenceCode": req_obj.reference_code,
        "status": req_obj.status,
        "deliveryStatus": "received_request",
        "doctorHandoffReceived": bool(handoff_obj),
        "doctorHandoffStatus": handoff_obj.delivery_status if handoff_obj else "none",
        "duplicatePrevented": False,
        "idempotentReplay": False,
        "confirmed": False,
        "message": (
            "Request and restricted patient-approved consultation summary received (awaiting reception confirmation and physician review)."
            if handoff_obj
            else "Request received as pending; it is confirmed only after reception contacts you."
        ),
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
    allowed_branches = _allowed_branches_for_user(request.user)

    if request.method == "POST":
        action = request.POST.get("action", "")
        if action == "purge_expired":
            if not can_purge:
                return HttpResponseForbidden("Purge permission required.")
            expired_qs = AppointmentRequest.objects.filter(retention_expires_at__lte=timezone.now())
            if allowed_branches is not None:
                expired_qs = expired_qs.filter(branch_slug__in=allowed_branches)
            deleted_count = expired_qs.count()
            expired_qs.delete()
            messages.success(request, f"Purged {deleted_count} expired appointment request(s).")
            return redirect("aastha_reception_dashboard")

        if not can_manage:
            return HttpResponseForbidden("Confirmation/management permission required.")

        req_id = request.POST.get("request_id")
        obj = get_object_or_404(AppointmentRequest, pk=req_id)
        if allowed_branches is not None and obj.branch_slug not in allowed_branches:
            return HttpResponseForbidden("Branch permission denied for this appointment request.")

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

    base_qs = AppointmentRequest.objects.select_related("doctor").prefetch_related("audit_events")
    if allowed_branches is not None:
        base_qs = base_qs.filter(branch_slug__in=allowed_branches)

    today = timezone.localdate()
    view_tab = request.GET.get("view", "all").strip().lower()
    branch_filter = request.GET.get("branch", "").strip()
    status_filter = request.GET.get("status", "").strip()
    date_filter = request.GET.get("date", "").strip()
    doctor_filter = request.GET.get("doctor", "").strip()
    search_q = request.GET.get("q", "").strip()[:80]

    qs = base_qs
    if view_tab == "today":
        qs = qs.filter(Q(preferred_date=today) | Q(created_at__date=today))
    elif view_tab == "upcoming":
        qs = qs.filter(preferred_date__gte=today).exclude(status__in={"cancelled", "completed"})
    elif view_tab == "pending":
        qs = qs.filter(status__in={"pending", "reviewed"})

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
    if search_q:
        qs = qs.filter(
            Q(reference_code__icontains=search_q)
            | Q(requester_name__icontains=search_q)
            | Q(requester_mobile__icontains=search_q)
        )

    # Identify active mobile numbers with multiple recent requests (duplicate warning for receptionists!)
    recent_active_mobiles = list(
        base_qs.filter(
            created_at__gte=timezone.now() - timedelta(days=7),
            status__in={"pending", "reviewed", "confirmed", "rescheduled"},
        ).values_list("requester_mobile", flat=True)
    )
    dup_mobiles = {m for m, c in Counter(recent_active_mobiles).items() if c > 1 and m}

    items = list(qs[:100])
    # STRICT DATA MINIMIZATION: Reception staff NEVER receive clinical narratives or sensitive disclosure flags!
    handoff_status_by_req_id = dict(
        DoctorClinicalHandoff.objects.filter(appointment_request_id__in=[it.pk for it in items]).values_list(
            "appointment_request_id", "delivery_status"
        )
    )
    for item in items:
        item.has_duplicate_warning = item.requester_mobile in dup_mobiles
        h_status = handoff_status_by_req_id.get(item.pk)
        item.has_doctor_handoff = bool(h_status)
        item.doctor_handoff_status = h_status or ""

    can_view_doctor_handoff = request.user.is_superuser or request.user.has_perm("home.view_doctor_clinical_handoff")

    counts = {
        "total": base_qs.count(),
        "today": base_qs.filter(Q(preferred_date=today) | Q(created_at__date=today)).count(),
        "upcoming": base_qs.filter(preferred_date__gte=today).exclude(status__in={"cancelled", "completed"}).count(),
        "pending": base_qs.filter(status__in={"pending", "reviewed"}).count(),
        "confirmed": base_qs.filter(status="confirmed").count(),
        "karan_nagar": base_qs.filter(branch_slug="karan-nagar").count(),
        "paloura": base_qs.filter(branch_slug="paloura").count(),
        "expired": base_qs.filter(retention_expires_at__lte=timezone.now()).count(),
    }

    visible_branches = [
        (code, label)
        for code, label in APPOINTMENT_BRANCH_CHOICES
        if allowed_branches is None or code in allowed_branches
    ]

    return render(
        request,
        "home/admin/reception_dashboard.html",
        {
            "requests_list": items,
            "counts": counts,
            "doctors": Doctor.objects.filter(is_active=True).order_by("name"),
            "branch_choices": visible_branches,
            "status_choices": APPOINTMENT_STATUS_CHOICES,
            "filters": {
                "view": view_tab,
                "branch": branch_filter,
                "status": status_filter,
                "date": date_filter,
                "doctor": doctor_filter,
                "q": search_q,
            },
            "branch_scope_label": ", ".join(sorted(allowed_branches)) if allowed_branches else "All branches",
            "can_manage": can_manage,
            "can_purge": can_purge,
            "can_view_doctor_handoff": can_view_doctor_handoff,
            "capture_enabled": reception_capture_enabled(),
        },
    )


@require_admin_access
def doctor_clinical_handoff_view(request):
    """Restricted physician-only clinical handoff view (403 Forbidden for regular receptionists)."""
    if not (request.user.is_superuser or request.user.has_perm("home.view_doctor_clinical_handoff")):
        return HttpResponseForbidden("Authorized physician permission required to view clinical handoffs.")

    can_review = request.user.is_superuser or request.user.has_perm("home.review_doctor_clinical_handoff")

    if request.method == "POST":
        if not can_review:
            return HttpResponseForbidden("Physician review permission required.")
        handoff_id = request.POST.get("handoff_id")
        handoff = get_object_or_404(DoctorClinicalHandoff.objects.select_related("appointment_request"), pk=handoff_id)
        review_note = str(request.POST.get("doctor_review_note", "")).strip()[:1000]
        old_status = handoff.delivery_status
        handoff.delivery_status = "doctor_reviewed"
        handoff.doctor_reviewed_by = request.user
        handoff.doctor_reviewed_at = timezone.now()
        if review_note or "doctor_review_note" in request.POST:
            handoff.doctor_review_note = review_note
        handoff.save()
        # Audit event logs ONLY status transition (ZERO sensitive clinical text!)
        AppointmentAuditEvent.objects.create(
            appointment_request=handoff.appointment_request,
            actor=request.user,
            actor_username=request.user.get_username(),
            action="doctor_reviewed",
            from_status=old_status,
            to_status="doctor_reviewed",
            note="Restricted clinical handoff marked doctor_reviewed by authorized physician.",
        )
        messages.success(
            request,
            f"Marked clinical handoff for {handoff.appointment_request.reference_code} as Doctor Reviewed.",
        )
        return redirect("aastha_doctor_handoff")

    status_filter = request.GET.get("status", "").strip()
    qs = DoctorClinicalHandoff.objects.select_related("appointment_request", "doctor_reviewed_by")
    if status_filter in {"received_request", "doctor_reviewed"}:
        qs = qs.filter(delivery_status=status_filter)

    return render(
        request,
        "home/admin/doctor_handoff.html",
        {
            "handoffs": list(qs[:100]),
            "counts": {
                "total": DoctorClinicalHandoff.objects.count(),
                "awaiting_review": DoctorClinicalHandoff.objects.filter(delivery_status="received_request").count(),
                "doctor_reviewed": DoctorClinicalHandoff.objects.filter(delivery_status="doctor_reviewed").count(),
            },
            "status_filter": status_filter,
            "can_review": can_review,
            "capture_enabled": reception_capture_enabled(),
        },
    )
