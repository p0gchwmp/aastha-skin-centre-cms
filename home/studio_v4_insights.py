"""Phase 7.4 — Privacy-Conscious Aggregate Insights Endpoint & Funnel Aggregator.

Strict zero-PII contract:
- Accepts ONLY allowlisted metric_key + allowlisted enum dimension.
- Refuses any request containing forbidden personal/medical keys (name, mobile, email,
  transcript, query, symptom, concern, notes, message).
- Requires explicit analytics consent flag (`consent: true`).
- Distinguishes Interest -> Draft Created/Completed -> WhatsApp Handoff (Not Confirmed)
  -> Reception-Confirmed Appointments (from genuinely confirmed AppointmentRequest rows).
"""

from __future__ import annotations

import json
import threading
import time
from datetime import timedelta

from django.db.models import F, Sum
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt

from home.models import AGGREGATE_METRIC_KEYS, AppointmentRequest, DailyAggregateMetric

MAX_METRIC_BODY_BYTES = 2048
_METRIC_LOCK = threading.Lock()
_METRIC_IP_HITS: dict[str, list[float]] = {}
_METRIC_DEDUPE: dict[str, float] = {}


def _allow_metric_hit(request, metric_key: str, dimension: str, dedupe_token: str = "") -> tuple[bool, str]:
    ip = request.META.get("HTTP_X_FORWARDED_FOR", "").split(",")[0].strip() or request.META.get("REMOTE_ADDR", "local")
    now = time.monotonic()
    with _METRIC_LOCK:
        recent = [t for t in _METRIC_IP_HITS.get(ip, []) if now - t < 60.0]
        if len(recent) >= 60:
            _METRIC_IP_HITS[ip] = recent
            return False, "rate_limited"
        if dedupe_token:
            dkey = f"{ip}:{metric_key}:{dimension}:{dedupe_token[:32]}"
            prev = _METRIC_DEDUPE.get(dkey, 0.0)
            if now - prev < 10.0:
                return False, "duplicate_event_ignored"
            _METRIC_DEDUPE[dkey] = now
        recent.append(now)
        _METRIC_IP_HITS[ip] = recent
        return True, "ok"

ALLOWED_METRIC_KEYS = {k for k, _ in AGGREGATE_METRIC_KEYS}
ALLOWED_DIMENSIONS = frozenset({
    "all",
    "karan_nagar",
    "paloura",
    "not_selected",
    "treatment",
    "concern",
    "journal",
    "desktop",
    "mobile",
    "phone",
    "whatsapp",
    "directions",
    "home",
    "doctor",
    "locations",
    "booking",
})
FORBIDDEN_KEYS = frozenset({
    "name", "mobile", "phone", "email", "transcript", "query",
    "symptom", "symptoms", "concern", "notes", "message", "patient",
})


def increment_aggregate_metric(metric_key: str, dimension: str = "all") -> bool:
    if metric_key not in ALLOWED_METRIC_KEYS:
        return False
    dim = dimension if dimension in ALLOWED_DIMENSIONS else "all"
    today = timezone.localdate()
    obj, created = DailyAggregateMetric.objects.get_or_create(
        metric_date=today,
        metric_key=metric_key,
        dimension=dim,
        defaults={"count": 1},
    )
    if not created:
        DailyAggregateMetric.objects.filter(pk=obj.pk).update(count=F("count") + 1)
    return True


@csrf_exempt
def record_aggregate_metric_view(request):
    if request.method != "POST":
        return JsonResponse({"error": "method_not_allowed"}, status=405)

    origin = request.headers.get("Origin", "")
    host = request.get_host()
    if origin and host not in origin:
        return JsonResponse({"error": "origin_mismatch"}, status=403)

    if request.body and len(request.body) > MAX_METRIC_BODY_BYTES:
        return JsonResponse({"error": "payload_too_large"}, status=413)

    try:
        body = json.loads(request.body.decode("utf-8")) if request.body else {}
    except (ValueError, UnicodeDecodeError):
        return JsonResponse({"error": "invalid_json"}, status=400)

    if not isinstance(body, dict):
        return JsonResponse({"error": "invalid_payload"}, status=400)

    if any(k.lower() in FORBIDDEN_KEYS for k in body.keys()):
        return JsonResponse({"error": "pii_or_medical_fields_rejected"}, status=400)

    if not body.get("consent"):
        return JsonResponse({"recorded": False, "reason": "analytics_consent_not_granted"}, status=200)

    metric_key = str(body.get("metricKey") or "").strip()
    dimension = str(body.get("dimension") or "all").strip().lower()
    dedupe_token = str(body.get("dedupeToken") or "").strip()
    if metric_key not in ALLOWED_METRIC_KEYS:
        return JsonResponse({"error": "disallowed_metric_key"}, status=400)
    if dimension not in ALLOWED_DIMENSIONS:
        dimension = "all"

    allowed, reason = _allow_metric_hit(request, metric_key, dimension, dedupe_token)
    if not allowed:
        status_code = 429 if reason == "rate_limited" else 200
        return JsonResponse({"recorded": False, "reason": reason}, status=status_code)

    increment_aggregate_metric(metric_key, dimension)
    resp = JsonResponse({"recorded": True, "metricKey": metric_key, "dimension": dimension})
    resp["Cache-Control"] = "no-store"
    return resp


def build_insights_summary(days: int = 30) -> dict:
    cutoff = timezone.localdate() - timedelta(days=days)
    qs = DailyAggregateMetric.objects.filter(metric_date__gte=cutoff)

    def total_for(key: str, dimension: str | None = None) -> int:
        sub = qs.filter(metric_key=key)
        if dimension is not None:
            sub = sub.filter(dimension=dimension)
        return int(sub.aggregate(total=Sum("count"))["total"] or 0)

    dew_ok = total_for("dew_response_success")
    dew_unanswered = total_for("dew_unanswered_query")
    dew_total_q = dew_ok + dew_unanswered
    dew_success_pct = round((dew_ok / dew_total_q) * 100) if dew_total_q else None

    received_total = AppointmentRequest.objects.count()
    confirmed_count = AppointmentRequest.objects.filter(status="confirmed").count()
    pending_count = AppointmentRequest.objects.filter(status="pending").count()

    return {
        "windowDays": days,
        "funnel": {
            "interest": total_for("dew_consultation_interest") + total_for("guide_opened"),
            "guidesOpened": total_for("guide_opened"),
            "draftsStarted": total_for("dew_appointment_draft_started"),
            "draftsCompleted": total_for("dew_appointment_draft_completed"),
            "whatsappHandoffs": total_for("dew_whatsapp_handoff_initiated"),
            "receivedRequests": received_total,
            "receptionPending": pending_count,
            "receptionConfirmed": confirmed_count,
        },
        "branches": {
            "karanNagar": total_for("clinic_interest", "karan_nagar") + total_for("dew_whatsapp_handoff_initiated", "karan_nagar"),
            "paloura": total_for("clinic_interest", "paloura") + total_for("dew_whatsapp_handoff_initiated", "paloura"),
        },
        "assistant": {
            "opened": total_for("dew_assistant_opened"),
            "responsesSucceeded": dew_ok,
            "unanswered": dew_unanswered,
            "successRatePct": dew_success_pct,
            "contactClicks": total_for("dew_clinic_contact_clicked"),
        },
        "devices": {
            "desktop": total_for("device_desktop"),
            "mobile": total_for("device_mobile"),
        },
    }
