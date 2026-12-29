"""Phase 10.1D Release Freeze — Wagtail Clinical Education Review Queue.

Provides a straightforward, physician-oriented Wagtail admin workflow at
`/admin/clinical-education-review/` so Dr. Cheena Langer can review, edit,
approve, or reject/withdraw the 11 Dermatology Education Library modules
(plus any custom `DermaDewKnowledgeEntry` records) without writing code.

Governance guarantee:
- Unapproved (`draft` / `pending_clinician_review`) entries NEVER enter Derma Dew's
  publicly authoritative knowledge unless `review_status == "approved"`, `live == True`,
  and `is_active == True`.
- Rejecting/withdrawing an entry sets `review_status = "archived"`, `is_active = False`,
  and `live = False`, immediately suppressing it across the website.
"""

from __future__ import annotations

from django.conf import settings
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect, render
from wagtail.admin.auth import require_admin_access

from home.models import DermaDewKnowledgeEntry, Doctor
from home.studio_v4_education_library import BASELINE_EDUCATION_LIBRARY


def _user_can_review_clinical_education(user) -> bool:
    if not user or not user.is_authenticated:
        return False
    return bool(
        user.is_superuser
        or user.has_perm("home.view_doctor_clinical_handoff")
        or user.has_perm("home.change_dermadewknowledgeentry")
    )


def _baseline_by_slug() -> dict[str, dict]:
    return {item["slug"]: item for item in BASELINE_EDUCATION_LIBRARY}


def seed_baseline_education_drafts() -> int:
    """Idempotently creates draft Wagtail records for all 11 baseline modules not yet in DB."""
    existing_slugs = set(DermaDewKnowledgeEntry.objects.values_list("slug", flat=True))
    created = 0
    for idx, item in enumerate(BASELINE_EDUCATION_LIBRARY, start=10):
        slug = item["slug"]
        if slug in existing_slugs:
            continue
        entry = DermaDewKnowledgeEntry.objects.create(
            title=item["title"],
            slug=slug,
            category=item.get("category", "approved_response"),
            synonyms_csv=", ".join(item.get("synonyms") or []),
            approved_answer=item["answer"],
            source_citation=item.get("citation", "Aastha Dermatology Patient Education Library"),
            review_status="draft",
            is_active=True,
            sort_order=idx,
            live=False,
        )
        try:
            entry.save_revision()
        except Exception:
            pass
        created += 1
    return created


def _resolve_reviewer_doctor():
    return (
        Doctor.objects.filter(name__icontains="Cheena Langer").first()
        or Doctor.objects.filter(is_active=True).first()
    )


@require_admin_access
def clinical_education_review_view(request):
    if not _user_can_review_clinical_education(request.user):
        raise PermissionDenied("Clinical education review requires clinician or authorized editor permissions.")

    baseline_map = _baseline_by_slug()

    if request.method == "POST":
        action = (request.POST.get("action") or "").strip()
        if action == "seed_baseline":
            created = seed_baseline_education_drafts()
            if created:
                messages.success(
                    request,
                    f"Loaded {created} baseline dermatology education module(s) as Drafts awaiting Dr. Cheena Langer's review. None are live yet.",
                )
            else:
                messages.info(request, "All 11 baseline dermatology education modules are already present in the review queue.")
            return redirect("aastha_clinical_education_review")

        slug = (request.POST.get("slug") or "").strip()
        if slug and action in {"approve", "save_draft", "reject"}:
            entry = DermaDewKnowledgeEntry.objects.filter(slug=slug).first()
            base = baseline_map.get(slug)
            if not entry and base:
                entry = DermaDewKnowledgeEntry.objects.create(
                    title=base["title"],
                    slug=slug,
                    category=base.get("category", "approved_response"),
                    synonyms_csv=", ".join(base.get("synonyms") or []),
                    approved_answer=base["answer"],
                    source_citation=base.get("citation", "Aastha Dermatology Patient Education Library"),
                    review_status="draft",
                    is_active=True,
                    live=False,
                )

            if entry:
                new_title = (request.POST.get("title") or entry.title).strip()[:180]
                new_synonyms = (request.POST.get("synonyms_csv") or "").strip()
                new_answer = (request.POST.get("approved_answer") or "").strip()
                new_citation = (request.POST.get("source_citation") or entry.source_citation).strip()[:220]

                if new_title:
                    entry.title = new_title
                if new_answer:
                    entry.approved_answer = new_answer
                entry.synonyms_csv = new_synonyms
                entry.source_citation = new_citation

                if action == "approve":
                    entry.review_status = "approved"
                    entry.is_active = True
                    entry.live = True
                    if not entry.reviewed_by:
                        entry.reviewed_by = _resolve_reviewer_doctor()
                    entry.save()
                    try:
                        rev = entry.save_revision(user=request.user)
                        rev.publish(user=request.user)
                    except Exception:
                        pass
                    messages.success(
                        request,
                        f"Approved and published '{entry.title}' for Derma Dew authoritative guidance.",
                    )
                elif action == "save_draft":
                    entry.review_status = "draft"
                    entry.is_active = True
                    entry.live = False
                    entry.save()
                    try:
                        entry.save_revision(user=request.user)
                    except Exception:
                        pass
                    messages.info(
                        request,
                        f"Saved edits to '{entry.title}' as Draft (not publicly live until approved).",
                    )
                elif action == "reject":
                    entry.review_status = "archived"
                    entry.is_active = False
                    entry.live = False
                    entry.save()
                    try:
                        entry.save_revision(user=request.user)
                    except Exception:
                        pass
                    messages.warning(
                        request,
                        f"Rejected and withdrew '{entry.title}'. It is excluded from Derma Dew.",
                    )
        return redirect("aastha_clinical_education_review")

    # Build unified review queue: all 11 baseline modules + any extra Wagtail entries
    db_entries = {e.slug: e for e in DermaDewKnowledgeEntry.objects.select_related("reviewed_by", "linked_page").all()}
    queue_items = []
    seen_slugs = set()

    for base in BASELINE_EDUCATION_LIBRARY:
        slug = base["slug"]
        seen_slugs.add(slug)
        db = db_entries.get(slug)
        if db:
            status = "approved" if (db.live and db.is_active and db.review_status == "approved") else (
                "rejected" if (not db.is_active or db.review_status == "archived") else "pending"
            )
            queue_items.append({
                "slug": slug,
                "is_baseline": True,
                "in_db": True,
                "pk": db.pk,
                "topic": base["topic"],
                "title": db.title,
                "synonyms_csv": db.synonyms_csv,
                "approved_answer": db.approved_answer,
                "source_citation": db.source_citation,
                "status": status,
                "review_status_raw": db.review_status,
                "reviewed_by": db.reviewed_by.name if db.reviewed_by else "",
                "updated_at": db.updated_at,
            })
        else:
            queue_items.append({
                "slug": slug,
                "is_baseline": True,
                "in_db": False,
                "pk": None,
                "topic": base["topic"],
                "title": base["title"],
                "synonyms_csv": ", ".join(base.get("synonyms") or []),
                "approved_answer": base["answer"],
                "source_citation": base.get("citation", ""),
                "status": "pending",
                "review_status_raw": "pending_clinician_review",
                "reviewed_by": "",
                "updated_at": None,
            })

    for slug, db in sorted(db_entries.items()):
        if slug in seen_slugs:
            continue
        status = "approved" if (db.live and db.is_active and db.review_status == "approved") else (
            "rejected" if (not db.is_active or db.review_status == "archived") else "pending"
        )
        queue_items.append({
            "slug": slug,
            "is_baseline": False,
            "in_db": True,
            "pk": db.pk,
            "topic": db.category,
            "title": db.title,
            "synonyms_csv": db.synonyms_csv,
            "approved_answer": db.approved_answer,
            "source_citation": db.source_citation,
            "status": status,
            "review_status_raw": db.review_status,
            "reviewed_by": db.reviewed_by.name if db.reviewed_by else "",
            "updated_at": db.updated_at,
        })

    counts = {
        "total": len(queue_items),
        "baseline_total": len(BASELINE_EDUCATION_LIBRARY),
        "approved": sum(1 for x in queue_items if x["status"] == "approved"),
        "pending": sum(1 for x in queue_items if x["status"] == "pending"),
        "rejected": sum(1 for x in queue_items if x["status"] == "rejected"),
        "unseeded": sum(1 for x in queue_items if x["is_baseline"] and not x["in_db"]),
    }

    return render(
        request,
        "home/admin/clinical_education_review.html",
        {
            "queue_items": queue_items,
            "counts": counts,
            "allow_unreviewed": bool(getattr(settings, "AASTHA_ALLOW_UNREVIEWED_EDUCATION", False)),
        },
    )
