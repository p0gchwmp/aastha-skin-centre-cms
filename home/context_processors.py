"""Common public-template data and canonical search-engine metadata."""

import os

from django.conf import settings

from .models import ClinicLocation, Doctor, SiteSettings
from .complete_preview import studio_v3_enabled, studio_v4_release_enabled, studio_v4_renderer_enabled


def _env_flag(name: str, default: bool = False) -> bool:
    """Read a conservative boolean environment feature flag."""

    value = os.environ.get(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def site_collections(request):
    if request.path.startswith("/admin/"):
        return {}
    from .complete_preview import enabled as complete_enabled, richness_enabled, care_enabled, studio_enabled
    complete = complete_enabled(request)
    complete_home = (complete or studio_v4_release_enabled()) and request.path == '/'

    clinics = list(
        ClinicLocation.objects.filter(is_active=True, live=True).order_by(
            "sort_order", "name"
        )
    )
    doctors = list(
        Doctor.objects.filter(is_active=True, live=True).order_by(
            "sort_order", "name"
        )
    )
    SiteSettings.for_request(request)
    host = request.get_host().split(":", 1)[0].lower()
    is_render_host = host.endswith(".onrender.com")
    configured_public_host_is_render = bool(
        settings.PUBLIC_SITE_HOST
        and settings.PUBLIC_SITE_HOST.endswith(".onrender.com")
    )
    staff_review_mode = bool(getattr(settings, "AASTHA_STAFF_REVIEW_MODE", False))
    staff_review_feedback = bool(
        getattr(settings, "AASTHA_STAFF_REVIEW_FEEDBACK", False) or staff_review_mode
    )
    staff_review_intercept_comms = bool(
        getattr(settings, "AASTHA_STAFF_REVIEW_INTERCEPT_COMMS", False) or staff_review_mode
    )
    staff_review_release_id = (
        getattr(settings, "AASTHA_STAFF_REVIEW_RELEASE_ID", "")
        or os.environ.get("AASTHA_RELEASE_ID", "").strip()
        or os.environ.get("RENDER_GIT_COMMIT", "").strip()[:12]
        or "local-review"
    )
    site_is_public = bool(
        not staff_review_mode
        and settings.PUBLIC_SITE_HOST
        and host == settings.PUBLIC_SITE_HOST
        and not is_render_host
    )
    configured_origin = (
        settings.PUBLIC_SITE_URL
        if settings.PUBLIC_SITE_URL and not configured_public_host_is_render
        else ""
    )
    origin = configured_origin or f"{request.scheme}://{request.get_host()}"
    canonical_url = f"{origin}{request.path}"

    return {
        "clinic_locations": clinics,
        "active_doctors": doctors,
        "site_is_public": site_is_public,
        "public_site_url": configured_origin,
        "canonical_url": canonical_url,
        "complete_experience_enabled": complete,
        "complete_home_enabled": complete_home,
        "richness_enabled": richness_enabled(request),
        "care_edition_enabled": care_enabled(request),
        "studio_enabled": studio_enabled(request),
        "studio_v3_enabled": studio_v3_enabled(request),
        "studio_v4_enabled": studio_v4_renderer_enabled(request),
        "studio_v4_release": studio_v4_release_enabled(),
        "studio_v4_premium": (
            (
                getattr(settings, "STUDIO_V4_PREMIUM_MOTION", False)
                or (
                    getattr(settings, "STUDIO_V4_PREMIUM_REVIEW", False)
                    and host in {"127.0.0.1", "localhost", "testserver"}
                )
            )
            and studio_v4_renderer_enabled(request)
        ),
        "editorial_prototype": (
            request.GET.get("prototype", "")
            if getattr(settings, "EDITORIAL_PROTOTYPE_QUERIES", True)
            and not studio_v4_release_enabled()
            else ""
        ),
        # A loopback-only creative workbench, never a public renderer selector.
        "flagship_preview_enabled": bool(
            (settings.DEBUG or getattr(settings, "FLAGSHIP_LOCAL_REVIEW", False))
            and host in {"127.0.0.1", "localhost", "testserver"}
            and request.path == "/"
            and (request.GET.get("prototype") in {"flagship", "flagship-rich"} or complete_home)
            and _env_flag("AASTHA_EDITORIAL_V37", False)
        ),
        "flagship_rich_enabled": bool(
            (settings.DEBUG or getattr(settings, "FLAGSHIP_LOCAL_REVIEW", False))
            and host in {"127.0.0.1", "localhost", "testserver"}
            and request.path == "/"
            and (request.GET.get("prototype") == "flagship-rich" or complete_home)
            and _env_flag("AASTHA_EDITORIAL_V37", False)
        ),
        # Production-safe rollout switch. It is intentionally environment based
        # so the editorial frontend can be deployed and tested without changing
        # page data or publishing revisions in Wagtail.
        "editorial_v37_enabled": studio_v4_release_enabled() or _env_flag("AASTHA_EDITORIAL_V37", False),
        "reception_capture_enabled": bool(getattr(settings, "AASTHA_ENABLE_RECEPTION_CAPTURE", False)),
        "staff_review_mode": staff_review_mode,
        "staff_review_feedback_enabled": staff_review_feedback,
        "staff_review_intercept_comms": staff_review_intercept_comms,
        "staff_review_release_id": staff_review_release_id,
    }
