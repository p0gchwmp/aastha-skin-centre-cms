from urllib.parse import urlsplit

from django.contrib import messages
from django.shortcuts import render
from django.templatetags.static import static
from django.urls import path, reverse
from django.utils.html import format_html
from django.utils.safestring import mark_safe
from wagtail import hooks
from wagtail.admin.auth import require_admin_access
from wagtail.admin.menu import MenuItem
from wagtail.admin.ui.components import Component
from wagtail.images import get_image_model
from wagtail.models import Page, Site

from .models import (
    BlogPage,
    ClinicFAQ,
    ClinicLocation,
    ConditionPage,
    ContentIndexPage,
    DermaDewKnowledgeEntry,
    Doctor,
    ExactPageLayout,
    ReusableSection,
    TreatmentPage,
)
from .studio_image_operations import StudioPortraitCrop
from .studio_v4_education_review import clinical_education_review_view
from .studio_v4_insights import build_insights_summary
from .studio_v4_reception import doctor_clinical_handoff_view, reception_dashboard_view
from .studio_v4_staff_feedback import staff_feedback_register_view


@hooks.register("register_image_operations")
def studio_image_operations():
    return [("studioportrait", StudioPortraitCrop)]


@hooks.register("insert_global_admin_css")
def global_admin_css():
    return format_html(
        '<link rel="stylesheet" href="{}"><link rel="stylesheet" href="{}">',
        static("css/aastha_admin.css"),
        static("css/future-editor-admin.css"),
    )


class WebsiteControlPanel(Component):
    name = "aastha-control-panel"
    order = 50

    def render_html(self, parent_context):
        request = parent_context["request"]
        site = Site.find_for_request(request) or Site.objects.filter(
            is_default_site=True
        ).first()
        site_id = site.pk if site else 1
        counts = {
            "pages": Page.objects.live().public().count(),
            "blogs": BlogPage.objects.live().public().count(),
            "clinical": (
                ConditionPage.objects.live().public().count()
                + TreatmentPage.objects.live().public().count()
            ),
            "doctors": Doctor.objects.filter(is_active=True, live=True).count(),
            "clinics": ClinicLocation.objects.filter(is_active=True, live=True).count(),
            "reusable": ReusableSection.objects.filter(is_active=True, live=True).count(),
            "exact": ExactPageLayout.objects.filter(enabled=True).count(),
            "dew_knowledge": DermaDewKnowledgeEntry.objects.filter(is_active=True, live=True).count(),
            "faqs": ClinicFAQ.objects.filter(is_active=True, live=True).count(),
        }
        return mark_safe(f"""
        <section class="aastha-control-panel">
          <div>
            <span class="aastha-admin-kicker">Website control centre</span>
            <h2>Choose what you want to change</h2>
            <p>Use <strong>Editable page content</strong> for existing wording,
            photographs and button destinations. Use Pages for page settings,
            hero images, new premium sections and complete builder layouts.
            Settings hold facts that must update everywhere, such as the fee,
            phone numbers and branding.</p>
            <div class="aastha-admin-stats">
              <span><strong>{counts["pages"]}</strong> live pages</span>
              <span><strong>{counts["exact"]}</strong> simple content editors</span>
              <span><strong>{counts["clinical"]}</strong> clinical pages</span>
              <span><strong>{counts["doctors"]}</strong> active doctors</span>
              <span><strong>{counts["clinics"]}</strong> active clinics</span>
              <span><strong>{counts["reusable"]}</strong> shared sections</span>
              <span><strong>{counts["dew_knowledge"]}</strong> assistant knowledge entries</span>
              <span><strong>{counts["faqs"]}</strong> clinic FAQs</span>
            </div>
            <div class="aastha-editor-workflows">
              <h3>Simple editing without code</h3>
              <ol>
                <li><strong>Change existing text, images or buttons:</strong> open Editable page content and choose the page path.</li>
                <li><strong>Change a page hero photograph:</strong> edit the Page and use Hero image.</li>
                <li><strong>Add a luxury text + photo section:</strong> edit the Page → Exact-design additions → Split text and media. Choose media left/right; the site handles the criss-cross reveal automatically.</li>
                <li><strong>Add a real before/after slider:</strong> edit the Page → Exact-design additions → Two-image comparison. Upload separate approved Before and After photographs; the draggable slider is automatic.</li>
                <li><strong>Add galleries, FAQs or treatment cards:</strong> use the matching visual block in Exact-design additions. Styling and motion are automatic.</li>
                <li><strong>Build or replace a page:</strong> choose Full visual page builder and drag sections into order.</li>
              </ol>
            </div>
          </div>
          <div class="aastha-admin-actions">
            <a href="/admin/snippets/home/exactpagelayout/">Edit existing page text, images and buttons</a>
            <a href="/admin/pages/">Edit page settings, hero images or premium sections</a>
            <a href="/admin/settings/home/sitesettings/{site_id}/">Edit global fee, phones and branding</a>
            <a href="/admin/images/">Upload or manage images</a>
            <a href="/admin/snippets/home/doctor/">Edit doctor profile and photograph</a>
            <a href="/admin/snippets/home/cliniclocation/">Edit clinic locations and photographs</a>
            <a href="/admin/clinical-education-review/">Review &amp; approve Derma Dew clinical education</a>
            <a href="/admin/snippets/home/dermadewknowledgeentry/">Manage Derma Dew knowledge &amp; synonyms</a>
            <a href="/admin/snippets/home/clinicfaq/">Manage structured clinic FAQs</a>
            <a href="/admin/snippets/home/reusablesection/add/">Create a reusable section</a>
            <a href="/admin/reports/">Review drafts, workflows and reports</a>
          </div>
        </section>
        """)




@require_admin_access
def website_insights(request):
    from home.seo_insights import build_seo_health_summary, import_gsc_csv_snapshot

    gsc_import_message = ""
    gsc_import_error = ""
    if request.method == "POST" and request.POST.get("action") == "import_gsc_csv":
        upload = request.FILES.get("gsc_csv_file")
        label = (request.POST.get("source_label") or "").strip()
        if not upload:
            gsc_import_error = "Please select a genuine Google Search Console CSV export to import."
        elif upload.size > 2 * 1024 * 1024:
            gsc_import_error = "CSV file exceeds the 2 MB limit."
        else:
            try:
                text = upload.read().decode("utf-8", errors="replace")
                snap = import_gsc_csv_snapshot(
                    text,
                    source_label=label or upload.name,
                    imported_by=getattr(request.user, "username", ""),
                )
                gsc_import_message = (
                    f"Imported '{snap.source_label}' ({snap.total_clicks} clicks / {snap.total_impressions} impressions)."
                )
            except ValueError as exc:
                gsc_import_error = str(exc)

    Image = get_image_model()
    metrics = {
        "pages": Page.objects.live().public().count(),
        "blogs": BlogPage.objects.live().public().count(),
        "treatments": TreatmentPage.objects.live().public().count(),
        "conditions": ConditionPage.objects.live().public().count(),
        "images": Image.objects.count(),
        "exact": ExactPageLayout.objects.filter(enabled=True).count(),
        "doctors": Doctor.objects.filter(is_active=True, live=True).count(),
        "clinics": ClinicLocation.objects.filter(is_active=True, live=True).count(),
        "reusable": ReusableSection.objects.filter(is_active=True, live=True).count(),
    }
    clinical_total = metrics["treatments"] + metrics["conditions"]
    metrics["clinical_total"] = clinical_total
    metrics["editorial_coverage"] = (
        round((metrics["exact"] / metrics["pages"]) * 100)
        if metrics["pages"]
        else 0
    )
    mix_total = max(1, metrics["treatments"] + metrics["conditions"] + metrics["blogs"])
    clinical_mix = {
        "treatments": round((metrics["treatments"] / mix_total) * 100),
        "conditions": round((metrics["conditions"] / mix_total) * 100),
        "blogs": round((metrics["blogs"] / mix_total) * 100),
    }
    return render(
        request,
        "home/admin/website_insights.html",
        {
            "metrics": metrics,
            "clinical_mix": clinical_mix,
            "insights": build_insights_summary(days=30),
            "seo_health": build_seo_health_summary(request=request),
            "gsc_import_message": gsc_import_message,
            "gsc_import_error": gsc_import_error,
            "bklit_note": (
                "Visual language follows Bklit UI chart composition; all counters "
                "below are strictly zero-PII daily aggregates."
            ),
        },
    )


@require_admin_access
def visual_editor_studio(request):
    editable_pages = []
    for p in Page.objects.live().public().filter(depth__gte=2).order_by("path")[:60]:
        url = p.get_url(request=request) or "/"
        editable_pages.append({"id": p.pk, "title": p.title, "url": url})
    treatments_idx = ContentIndexPage.objects.filter(index_kind="treatments").first()
    conditions_idx = ContentIndexPage.objects.filter(index_kind="conditions").first()
    blog_idx = ContentIndexPage.objects.filter(index_kind="blog").first()
    return render(
        request,
        "home/admin/visual_editor_studio.html",
        {
            "editable_pages": editable_pages,
            "preview_initial_url": editable_pages[0]["url"] if editable_pages else "/",
            "treatments_index_id": treatments_idx.pk if treatments_idx else None,
            "conditions_index_id": conditions_idx.pk if conditions_idx else None,
            "blog_index_id": blog_idx.pk if blog_idx else None,
        },
    )


@hooks.register("register_admin_urls")
def register_website_insights_urls():
    return [
        path("website-insights/", website_insights, name="aastha_website_insights"),
        path("visual-editor/", visual_editor_studio, name="aastha_visual_editor"),
        path("reception-requests/", reception_dashboard_view, name="aastha_reception_dashboard"),
        path("doctor-handoff/", doctor_clinical_handoff_view, name="aastha_doctor_handoff"),
        path("clinical-education-review/", clinical_education_review_view, name="aastha_clinical_education_review"),
        path("staff-feedback-register/", staff_feedback_register_view, name="aastha_staff_feedback_register"),
    ]


@hooks.register("register_admin_menu_item")
def register_staff_feedback_register_menu_item():
    return MenuItem(
        "Staff feedback",
        reverse("aastha_staff_feedback_register"),
        icon_name="comment",
        order=16,
    )


class ClinicalEducationReviewMenuItem(MenuItem):
    def is_shown(self, request):
        return bool(
            request.user.is_superuser
            or request.user.has_perm("home.view_doctor_clinical_handoff")
            or request.user.has_perm("home.change_dermadewknowledgeentry")
        )


@hooks.register("register_admin_menu_item")
def register_clinical_education_review_menu_item():
    return ClinicalEducationReviewMenuItem(
        "Clinical education review",
        reverse("aastha_clinical_education_review"),
        icon_name="doc-full-inverse",
        order=14,
    )


class DoctorHandoffMenuItem(MenuItem):
    def is_shown(self, request):
        return bool(
            request.user.is_superuser
            or request.user.has_perm("home.view_doctor_clinical_handoff")
        )


@hooks.register("register_admin_menu_item")
def register_doctor_handoff_menu_item():
    return DoctorHandoffMenuItem(
        "Doctor handoff",
        reverse("aastha_doctor_handoff"),
        icon_name="lock",
        order=13,
    )


@hooks.register("register_admin_menu_item")
def register_reception_menu_item():
    return MenuItem(
        "Reception requests",
        reverse("aastha_reception_dashboard"),
        icon_name="date",
        order=12,
    )


@hooks.register("register_admin_menu_item")
def register_website_insights_menu_item():
    return MenuItem(
        "Website insights",
        reverse("aastha_website_insights"),
        icon_name="site",
        order=55,
    )


@hooks.register("register_admin_menu_item")
def register_visual_editor_menu_item():
    return MenuItem(
        "Visual editor",
        reverse("aastha_visual_editor"),
        icon_name="edit",
        order=15,
    )


@hooks.register("construct_homepage_panels")
def add_control_panel(request, panels):
    panels.append(WebsiteControlPanel())


def _public_path(page, request):
    url = page.get_url(request=request) or ""
    path = urlsplit(url).path
    if path and not path.endswith("/"):
        path += "/"
    return path or "/"


@hooks.register("before_edit_page")
def explain_rendering_mode(request, page):
    specific = page.specific
    if not hasattr(specific, "layout_mode"):
        return
    public_path = _public_path(specific, request)
    exact_layout = ExactPageLayout.objects.filter(
        path=public_path,
        enabled=True,
    ).first()
    if exact_layout and specific.layout_mode == "hybrid":
        messages.info(
            request,
            format_html(
                "This page keeps its verified design. The Hero image field changes "
                "the live hero. To change existing wording, other images or buttons, "
                "open <a href=\"/admin/snippets/home/exactpagelayout/\">Editable "
                "page content</a> and choose <strong>{}</strong>. For new premium "
                "sections use Exact-design additions: Split text and media creates "
                "the criss-cross layout, and Two-image comparison creates a real "
                "draggable before/after slider when two distinct images are supplied.",
                public_path,
            ),
        )
    elif exact_layout and specific.layout_mode == "exact":
        messages.warning(
            request,
            format_html(
                "Exact-design-only mode is active. Existing wording, images and "
                "buttons remain editable in <a href=\"/admin/snippets/home/"
                "exactpagelayout/\">Editable page content</a>; added sections are "
                "hidden until the rendering mode changes."
            ),
        )
    elif specific.layout_mode == "builder":
        messages.info(
            request,
            "Full visual page builder mode is active. The public page follows the "
            "drag-and-drop order in the Full page builder field.",
        )


@hooks.register("construct_main_menu")
def simplify_main_menu(request, menu_items):
    preferred = {
        "explorer": 10,
        "images": 20,
        "documents": 30,
        "snippets": 40,
        "settings": 50,
        "reports": 60,
        "users": 70,
    }
    for item in menu_items:
        if item.name in preferred:
            item.order = preferred[item.name]
