"""Phase 10.3H — Zero-PII Search Intelligence & CMS SEO Health aggregator for Website Insights."""

from __future__ import annotations

import csv
import io
import re
from collections import Counter

from wagtail.models import Page, Site

from home.models import (
    BlogPage,
    ClinicLocation,
    ConditionPage,
    Doctor,
    SearchConsoleSnapshot,
    SiteSettings,
    TreatmentPage,
)
from home.seo_metadata import resolve_meta_description, resolve_page_title
from seo_support.models import ClinicSEOProfile, DoctorSEOProfile

_DOUBLE_BRAND_RE = re.compile(r"aastha.*\|.*aastha", re.IGNORECASE)


def build_seo_health_summary(request=None) -> dict:
    """Compute real live CMS SEO & clinical-review health directly from Wagtail records."""

    default_site = Site.objects.filter(is_default_site=True).first()
    if default_site is not None:
        pages = list(
            default_site.root_page.get_descendants(inclusive=True)
            .live()
            .public()
            .specific()
            .order_by("path")
        )
        site_settings = SiteSettings.for_site(default_site)
    else:
        pages = list(
            Page.objects.live().public().exclude(depth=1).specific().order_by("path")
        )
        site_settings = SiteSettings.objects.first()

    release_pages = []
    held_area_count = 0
    for p in pages:
        url = p.get_url(request=request) or p.url_path or ""
        if "/areas/" in url or p.slug == "areas":
            held_area_count += 1
            continue
        release_pages.append((p, url))

    titles = Counter()
    descriptions = Counter()
    missing_desc = 0
    double_brand = 0
    long_titles = 0
    sitemap_eligible = 0
    approved_clinical = 0
    pending_clinical = 0
    alerts: list[str] = []

    for p, url in release_pages:
        t = resolve_page_title(p, site_settings, request=request)
        d = resolve_meta_description(p, site_settings, request=request)
        titles[t] += 1
        if d:
            descriptions[d] += 1
        else:
            missing_desc += 1
            alerts.append(f"Missing description: {url}")
        if _DOUBLE_BRAND_RE.search(t):
            double_brand += 1
            alerts.append(f"Double-brand title: {url}")
        if len(t) > 65:
            long_titles += 1
        if not getattr(p, "noindex", False):
            sitemap_eligible += 1
        if isinstance(p, (TreatmentPage, ConditionPage, BlogPage)):
            if getattr(p, "review_status", "") == "approved":
                approved_clinical += 1
            else:
                pending_clinical += 1

    dup_titles = sum(1 for _, c in titles.items() if c > 1)
    dup_descs = sum(1 for _, c in descriptions.items() if c > 1)
    if dup_titles:
        alerts.append(f"{dup_titles} duplicate title(s) detected across release pages.")
    if dup_descs:
        alerts.append(f"{dup_descs} duplicate meta description(s) detected.")

    verified_clinics = sum(
        1 for prof in ClinicSEOProfile.objects.select_related("clinic").all() if prof.verification_complete
    )
    total_clinics = ClinicLocation.objects.filter(is_active=True, live=True).count()
    verified_doctors = sum(
        1 for prof in DoctorSEOProfile.objects.select_related("doctor").all() if prof.verification_complete
    )
    total_doctors = Doctor.objects.filter(is_active=True, live=True).count()

    latest_gsc = SearchConsoleSnapshot.objects.first()

    return {
        "releasePages": len(release_pages),
        "sitemapEligible": sitemap_eligible,
        "heldAreaPages": held_area_count,
        "missingDescriptions": missing_desc,
        "doubleBrandTitles": double_brand,
        "longTitlesOver65": long_titles,
        "duplicateTitles": dup_titles,
        "duplicateDescriptions": dup_descs,
        "approvedClinicalPages": approved_clinical,
        "pendingClinicalPages": pending_clinical,
        "verifiedClinicProfiles": verified_clinics,
        "totalClinics": total_clinics,
        "verifiedDoctorProfiles": verified_doctors,
        "totalDoctors": total_doctors,
        "alerts": alerts[:10],
        "latestGscSnapshot": latest_gsc,
    }


def _parse_float(raw: str) -> float:
    cleaned = str(raw or "").strip().replace(",", "").replace("%", "")
    try:
        return float(cleaned)
    except ValueError:
        return 0.0


def _parse_int(raw: str) -> int:
    return max(0, int(round(_parse_float(raw))))


def import_gsc_csv_snapshot(csv_text: str, *, source_label: str, imported_by: str = "") -> SearchConsoleSnapshot:
    """Parse a real Google Search Console CSV export (Queries or Pages) into a zero-PII snapshot."""

    reader = csv.DictReader(io.StringIO(csv_text.lstrip("\ufeff")))
    if not reader.fieldnames:
        raise ValueError("Empty CSV file or missing header row.")

    fields = {f.strip().lower(): f for f in reader.fieldnames if f}
    query_col = fields.get("top queries") or fields.get("query")
    page_col = fields.get("top pages") or fields.get("page")
    clicks_col = fields.get("clicks")
    imp_col = fields.get("impressions")
    ctr_col = fields.get("ctr")
    pos_col = fields.get("position")

    if not clicks_col or not imp_col or (not query_col and not page_col):
        raise ValueError(
            "CSV must include Search Console columns: ('Top queries' or 'Top pages'), 'Clicks', and 'Impressions'."
        )

    total_clicks = 0
    total_imp = 0
    weighted_pos = 0.0
    top_queries = []
    top_pages = []

    for row in reader:
        clicks = _parse_int(row.get(clicks_col, "0"))
        imp = _parse_int(row.get(imp_col, "0"))
        pos = _parse_float(row.get(pos_col, "0")) if pos_col else 0.0
        ctr_val = _parse_float(row.get(ctr_col, "0")) if ctr_col else (clicks / imp * 100.0 if imp else 0.0)
        total_clicks += clicks
        total_imp += imp
        weighted_pos += pos * imp

        if query_col and len(top_queries) < 25:
            q_txt = str(row.get(query_col) or "").strip()
            if q_txt:
                top_queries.append({"query": q_txt[:140], "clicks": clicks, "impressions": imp, "ctr": round(ctr_val, 2), "position": round(pos, 2)})
        if page_col and len(top_pages) < 25:
            p_txt = str(row.get(page_col) or "").strip()
            if p_txt:
                top_pages.append({"page": p_txt[:220], "clicks": clicks, "impressions": imp, "ctr": round(ctr_val, 2), "position": round(pos, 2)})

    avg_ctr = round((total_clicks / total_imp) * 100.0, 2) if total_imp else 0.0
    avg_pos = round(weighted_pos / total_imp, 2) if total_imp else 0.0

    return SearchConsoleSnapshot.objects.create(
        source_label=(source_label or "Manual Search Console CSV Import")[:160],
        total_impressions=total_imp,
        total_clicks=total_clicks,
        avg_ctr_pct=avg_ctr,
        avg_position=avg_pos,
        top_queries_json=top_queries,
        top_pages_json=top_pages,
        imported_by=(imported_by or "")[:120],
    )
