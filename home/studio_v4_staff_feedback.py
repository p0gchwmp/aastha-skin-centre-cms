"""Phase 10.4B — Staging-Only Staff Feedback Endpoint & Consolidated Wagtail Register.

Security & Privacy Contract:
- Public intake endpoint (`POST /__staff-review/feedback/`) returns 404 unless
  AASTHA_STAFF_REVIEW_FEEDBACK or AASTHA_STAFF_REVIEW_MODE is explicitly enabled.
- Enforces same-origin validation, 8 KB max payload, per-IP rate limiting, and
  automated zero-PII screening (rejects phone numbers, emails, Aadhaar/MRN patterns,
  and explicit patient-identifiable notes).
- Never relies on Render Free ephemeral disk for permanent feedback: every
  submission returns a copyable Markdown report + portable JSON export block so
  clinic staff can paste or share it immediately and the owner can import it into
  the permanent Wagtail Staff Feedback Register (`/admin/staff-feedback-register/`).
- Strictly separates Medical Content Approval (`medical_approval`) from ordinary
  Design, Content & Technical feedback (`editorial_design`).
"""

from __future__ import annotations

import json
import re
import secrets
import threading
import time
from urllib.parse import urlsplit

from django.conf import settings
from django.contrib import messages
from django.http import Http404, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from wagtail.admin.auth import require_admin_access

from home.models import (
    STAFF_FEEDBACK_CATEGORY_CHOICES,
    STAFF_FEEDBACK_STATUS_CHOICES,
    StaffReviewFeedback,
)

VALID_CATEGORIES = {k for k, _ in STAFF_FEEDBACK_CATEGORY_CHOICES}
CATEGORY_LABELS = dict(STAFF_FEEDBACK_CATEGORY_CHOICES)
VALID_STATUSES = {k for k, _ in STAFF_FEEDBACK_STATUS_CHOICES}
MAX_FEEDBACK_BYTES = 8192

_RATE_LOCK = threading.Lock()
_IP_HITS: dict[str, list[float]] = {}

# Clinic's own published public phone numbers are allowed if staff quote them in a correction;
# any other 10-digit mobile number, email address, Aadhaar, or patient-ID pattern is blocked.
_PUBLIC_CLINIC_DIGITS = {"9796676541", "7006613362"}
_EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
_MOBILE_RE = re.compile(r"(?<!\d)(?:\+?91[\s-]?)?([6-9]\d{9})(?!\d)")
_AADHAAR_RE = re.compile(r"(?<!\d)\d{4}[\s-]?\d{4}[\s-]?\d{4}(?!\d)")
_PATIENT_ID_RE = re.compile(
    r"\b(?:patient\s+(?:name|phone|mobile|id|mrn|record)|uhid|opd\s*no\.?|hiv\s*positive)\b",
    re.IGNORECASE,
)


def staff_feedback_enabled() -> bool:
    return bool(
        getattr(settings, "AASTHA_STAFF_REVIEW_FEEDBACK", False)
        or getattr(settings, "AASTHA_STAFF_REVIEW_MODE", False)
    )


def _check_rate_limit(request, max_per_min: int = 20) -> bool:
    ip = (
        request.META.get("HTTP_X_FORWARDED_FOR", "").split(",")[0].strip()
        or request.META.get("REMOTE_ADDR", "local")
    )
    now = time.monotonic()
    with _RATE_LOCK:
        recent = [t for t in _IP_HITS.get(ip, []) if now - t < 60.0]
        if len(recent) >= max_per_min:
            _IP_HITS[ip] = recent
            return False
        recent.append(now)
        _IP_HITS[ip] = recent
        return True


def detect_pii_violation(text: str) -> str | None:
    """Return a plain-language reason if feedback text appears to contain personal/patient PII."""
    if not text:
        return None
    if _EMAIL_RE.search(text):
        return "Please remove email addresses before submitting staff feedback."
    for match in _MOBILE_RE.finditer(text):
        digits = match.group(1)
        if digits not in _PUBLIC_CLINIC_DIGITS:
            return "Please remove personal phone numbers before submitting staff feedback."
    if _AADHAAR_RE.search(text):
        return "Please remove 12-digit identification numbers before submitting staff feedback."
    if _PATIENT_ID_RE.search(text):
        return "Do not include patient identifiers or private medical records in website review feedback."
    return None


def generate_feedback_reference() -> str:
    stamp = timezone.localdate().strftime("%Y%m%d")
    token = secrets.token_hex(2).upper()
    return f"FB-{stamp}-{token}"


def build_copyable_report(record: dict) -> str:
    track_label = (
        "Medical Content Approval (Requires Clinician Sign-Off)"
        if record["reviewTrack"] == "medical_approval"
        else "Design, Content & Technical Feedback"
    )
    viewport = (
        f"{record['viewportWidth']}x{record['viewportHeight']}"
        if record.get("viewportWidth") and record.get("viewportHeight")
        else "Unknown"
    )
    lines = [
        f"### Aastha V4 Staff Review Feedback — {record['referenceCode']}",
        f"- **Track:** {track_label}",
        f"- **Category:** {CATEGORY_LABELS.get(record['category'], record['category'])}",
        f"- **Status:** New",
        f"- **Page URL:** {record['pageUrl']}",
        f"- **Page Title:** {record.get('pageTitle') or '—'}",
        f"- **Device / Viewport:** {record.get('deviceSummary') or 'Unknown'} ({viewport})",
        f"- **Release ID:** `{record.get('releaseId') or 'unknown'}`",
        f"- **Reviewer:** {record.get('reviewerName') or 'Clinic Staff (anonymous)'}",
        f"- **Screenshot Noted:** {'Yes (attached locally by reviewer)' if record.get('hasScreenshotAttached') else 'No'}",
        "",
        f"**Summary:** {record['summary']}",
        "",
        f"**Details:**\n{record['details']}",
    ]
    return "\n".join(lines)


@csrf_exempt
def submit_staff_feedback(request):
    """Staging-only endpoint returning 404 when staff review feedback is disabled."""
    if not staff_feedback_enabled():
        raise Http404
    if request.method != "POST":
        return JsonResponse({"error": "method_not_allowed"}, status=405)

    origin = request.headers.get("Origin", "")
    host = request.get_host()
    if origin and host not in origin:
        return JsonResponse({"error": "origin_mismatch"}, status=403)

    if request.body and len(request.body) > MAX_FEEDBACK_BYTES:
        return JsonResponse({"error": "payload_too_large"}, status=413)

    if not _check_rate_limit(request):
        return JsonResponse({"error": "rate_limited"}, status=429)

    try:
        data = json.loads(request.body.decode("utf-8")) if request.body else {}
    except (ValueError, UnicodeDecodeError):
        return JsonResponse({"error": "invalid_json"}, status=400)

    category = str(data.get("category") or "content_correction").strip()
    if category not in VALID_CATEGORIES:
        category = "content_correction"

    summary = str(data.get("summary") or "").strip()[:220]
    details = str(data.get("details") or "").strip()[:2500]
    reviewer_name = str(data.get("reviewerName") or "").strip()[:120]
    page_url = str(data.get("pageUrl") or "").strip()[:500]
    page_title = str(data.get("pageTitle") or "").strip()[:240]
    device_summary = str(data.get("deviceSummary") or "").strip()[:160]
    release_id = (
        str(data.get("releaseId") or "").strip()[:64]
        or getattr(settings, "AASTHA_STAFF_REVIEW_RELEASE_ID", "")
        or "local-review"
    )
    has_screenshot = bool(data.get("hasScreenshotAttached"))

    try:
        vp_w = int(data.get("viewportWidth")) if data.get("viewportWidth") else None
        vp_h = int(data.get("viewportHeight")) if data.get("viewportHeight") else None
    except (TypeError, ValueError):
        vp_w, vp_h = None, None

    if len(summary) < 4:
        return JsonResponse(
            {"error": "validation_error", "message": "Please enter a brief summary (at least 4 characters)."},
            status=400,
        )
    if len(details) < 6:
        return JsonResponse(
            {"error": "validation_error", "message": "Please describe the suggested correction or issue."},
            status=400,
        )

    combined_for_pii = "\n".join([summary, details, reviewer_name])
    pii_reason = detect_pii_violation(combined_for_pii)
    if pii_reason:
        return JsonResponse({"error": "pii_blocked", "message": pii_reason}, status=400)

    parsed_path = urlsplit(page_url).path or "/"
    ref_code = generate_feedback_reference()
    review_track = "medical_approval" if category == "medical_correction" else "editorial_design"

    saved_in_session_db = False
    try:
        StaffReviewFeedback.objects.create(
            reference_code=ref_code,
            category=category,
            review_track=review_track,
            status="new",
            page_url=page_url or parsed_path,
            page_path=parsed_path[:300],
            page_title=page_title,
            release_id=release_id,
            device_summary=device_summary,
            viewport_width=vp_w,
            viewport_height=vp_h,
            reviewer_name=reviewer_name,
            summary=summary,
            details=details,
            has_screenshot_attached=has_screenshot,
        )
        saved_in_session_db = True
    except Exception:
        # On a disposable/read-only staging container, never lose the reviewer's work;
        # still return the copyable Markdown and portable JSON report cleanly.
        saved_in_session_db = False

    portable_record = {
        "schemaVersion": "aastha-staff-feedback-v1",
        "referenceCode": ref_code,
        "createdAt": timezone.now().isoformat(),
        "category": category,
        "reviewTrack": review_track,
        "status": "new",
        "pageUrl": page_url or parsed_path,
        "pagePath": parsed_path[:300],
        "pageTitle": page_title,
        "releaseId": release_id,
        "deviceSummary": device_summary,
        "viewportWidth": vp_w,
        "viewportHeight": vp_h,
        "reviewerName": reviewer_name,
        "summary": summary,
        "details": details,
        "hasScreenshotAttached": has_screenshot,
    }
    response = JsonResponse(
        {
            "ok": True,
            "referenceCode": ref_code,
            "reviewTrack": review_track,
            "savedInSessionDb": saved_in_session_db,
            "ephemeralStorageNotice": (
                "Important: this free review site uses disposable storage that resets on restart. "
                "To keep your feedback permanently, tap 'Copy feedback report' or 'Download .json' "
                "below and send it to the clinic coordinator for import into the master Feedback Register."
            ),
            "copyableMarkdown": build_copyable_report(portable_record),
            "exportRecord": portable_record,
        },
        status=201,
    )
    response["X-Robots-Tag"] = "noindex, nofollow"
    response["Cache-Control"] = "no-store"
    return response


def import_portable_feedback_records(raw_json_text: str) -> tuple[int, int]:
    """Import one or a list of portable staff feedback JSON objects into the consolidated register."""
    parsed = json.loads(raw_json_text)
    items = parsed if isinstance(parsed, list) else [parsed]
    created_count = 0
    skipped_count = 0
    for item in items:
        if not isinstance(item, dict):
            skipped_count += 1
            continue
        summary = str(item.get("summary") or "").strip()[:220]
        details = str(item.get("details") or "").strip()[:2500]
        if not summary or not details:
            skipped_count += 1
            continue
        if detect_pii_violation(f"{summary}\n{details}"):
            skipped_count += 1
            continue
        ref = str(item.get("referenceCode") or "").strip()[:32] or generate_feedback_reference()
        category = str(item.get("category") or "content_correction").strip()
        if category not in VALID_CATEGORIES:
            category = "content_correction"
        status = str(item.get("status") or "new").strip()
        if status not in VALID_STATUSES:
            status = "new"
        page_url = str(item.get("pageUrl") or "/").strip()[:500]
        page_path = str(item.get("pagePath") or urlsplit(page_url).path or "/").strip()[:300]
        _, created = StaffReviewFeedback.objects.get_or_create(
            reference_code=ref,
            defaults={
                "category": category,
                "review_track": "medical_approval" if category == "medical_correction" else "editorial_design",
                "status": status,
                "page_url": page_url,
                "page_path": page_path,
                "page_title": str(item.get("pageTitle") or "").strip()[:240],
                "release_id": str(item.get("releaseId") or "").strip()[:64],
                "device_summary": str(item.get("deviceSummary") or "").strip()[:160],
                "viewport_width": item.get("viewportWidth") or None,
                "viewport_height": item.get("viewportHeight") or None,
                "reviewer_name": str(item.get("reviewerName") or "").strip()[:120],
                "summary": summary,
                "details": details,
                "has_screenshot_attached": bool(item.get("hasScreenshotAttached")),
            },
        )
        if created:
            created_count += 1
        else:
            skipped_count += 1
    return created_count, skipped_count


@require_admin_access
def staff_feedback_register_view(request):
    """Consolidated Wagtail Admin Register separating Medical Content Approval from Design/Editorial."""
    if request.method == "POST":
        action = (request.POST.get("action") or "").strip()
        if action == "update_status":
            entry = get_object_or_404(StaffReviewFeedback, pk=request.POST.get("entry_id"))
            new_status = (request.POST.get("status") or "").strip()
            note = (request.POST.get("resolution_note") or "").strip()[:1200]
            if new_status in VALID_STATUSES:
                entry.status = new_status
                entry.resolution_note = note
                entry.reviewed_by_name = (
                    request.user.get_full_name() or request.user.get_username()
                )[:120]
                entry.save(update_fields=["status", "resolution_note", "reviewed_by_name", "updated_at"])
                messages.success(
                    request,
                    f"Updated {entry.reference_code} to '{entry.get_status_display()}'.",
                )
            return redirect("aastha_staff_feedback_register")

        if action == "import_json":
            raw_text = (request.POST.get("feedback_json") or "").strip()
            upload = request.FILES.get("feedback_file")
            if upload is not None:
                raw_text = upload.read(512 * 1024).decode("utf-8", errors="replace").strip()
            if not raw_text:
                messages.error(request, "Paste a copied feedback JSON block or upload a .json export file.")
            else:
                try:
                    created, skipped = import_portable_feedback_records(raw_text)
                    messages.success(
                        request,
                        f"Imported {created} feedback item(s) ({skipped} duplicate/skipped).",
                    )
                except Exception as exc:
                    messages.error(request, f"Could not parse feedback JSON: {exc}")
            return redirect("aastha_staff_feedback_register")

    if request.GET.get("export") == "markdown":
        entries = list(StaffReviewFeedback.objects.all())
        md_lines = [
            "# Aastha V4 — Consolidated Staff Review Feedback Register",
            "",
            "| Ref | Track | Category | Status | Page | Summary | Reviewer |",
            "|---|---|---|---|---|---|---|",
        ]
        for e in entries:
            md_lines.append(
                f"| `{e.reference_code}` | {e.get_review_track_display()} | {e.get_category_display()} | "
                f"{e.get_status_display()} | `{e.page_path}` | {e.summary.replace('|', '/')} | {e.reviewer_name or '—'} |"
            )
        resp = HttpResponse("\n".join(md_lines) + "\n", content_type="text/markdown; charset=utf-8")
        resp["Content-Disposition"] = 'attachment; filename="aastha-staff-feedback-register.md"'
        return resp

    track_filter = (request.GET.get("track") or "all").strip()
    status_filter = (request.GET.get("status") or "all").strip()
    qs = StaffReviewFeedback.objects.all()
    if track_filter in {"medical_approval", "editorial_design"}:
        qs = qs.filter(review_track=track_filter)
    if status_filter in VALID_STATUSES:
        qs = qs.filter(status=status_filter)

    all_qs = StaffReviewFeedback.objects.all()
    counts = {
        "total": all_qs.count(),
        "medical": all_qs.filter(review_track="medical_approval").count(),
        "editorial": all_qs.filter(review_track="editorial_design").count(),
        "new": all_qs.filter(status="new").count(),
        "under_review": all_qs.filter(status="under_review").count(),
        "approved": all_qs.filter(status="approved").count(),
        "fixed": all_qs.filter(status="fixed").count(),
        "rejected": all_qs.filter(status="rejected").count(),
    }

    return render(
        request,
        "home/admin/staff_feedback_register.html",
        {
            "entries": list(qs[:200]),
            "counts": counts,
            "track_filter": track_filter,
            "status_filter": status_filter,
            "status_choices": STAFF_FEEDBACK_STATUS_CHOICES,
        },
    )
