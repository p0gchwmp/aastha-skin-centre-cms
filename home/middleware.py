"""Small response helpers shared by every public page."""

from __future__ import annotations

import base64
import hmac

from django.conf import settings as django_settings
from django.http import Http404, HttpResponse

from .local_search import is_held_public_area_path
from .models import SiteSettings


class StagingAccessRestrictionMiddleware:
    """HTTP Basic Auth + Staff-Review Admin Lock gate for hosted staging environments.

    - Runs BEFORE WhiteNoiseMiddleware so authentication gates every protected page,
      API endpoint, media file, and static/private review asset.
    - Strictly opt-in in normal production (inactive unless STAGING_BASIC_AUTH_USER
      and STAGING_BASIC_AUTH_PASSWORD are configured, OR AASTHA_STAFF_REVIEW_MODE is True).
    - Fail-closed safeguard: when AASTHA_STAFF_REVIEW_MODE is True and credentials are
      missing, returns 503 rather than accidentally exposing an unauthenticated preview.
    - Blocks /admin/* and /django-admin/* for ordinary reviewers when
      AASTHA_STAFF_REVIEW_LOCK_ADMIN is True (403 Forbidden).
    - Always leaves /healthz/ open for Render health probes (with noindex + no-store).
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        path = request.path_info
        if path.rstrip("/") == "/healthz":
            return self.get_response(request)

        staff_review_mode = bool(getattr(django_settings, "AASTHA_STAFF_REVIEW_MODE", False))
        expected_user = getattr(django_settings, "STAGING_BASIC_AUTH_USER", "") or ""
        expected_pass = getattr(django_settings, "STAGING_BASIC_AUTH_PASSWORD", "") or ""

        if staff_review_mode and not (expected_user and expected_pass):
            response = HttpResponse(
                "Private staff review authentication credentials are not configured.",
                status=503,
            )
            response["X-Robots-Tag"] = "noindex, nofollow"
            response["Cache-Control"] = "no-store"
            return response

        if expected_user and expected_pass:
            authorized = False
            auth_header = request.META.get("HTTP_AUTHORIZATION", "")
            if auth_header.startswith("Basic "):
                try:
                    decoded = base64.b64decode(auth_header[6:].strip()).decode("utf-8")
                    user, _, password = decoded.partition(":")
                    if hmac.compare_digest(user, expected_user) and hmac.compare_digest(password, expected_pass):
                        authorized = True
                except Exception:
                    authorized = False
            if not authorized:
                response = HttpResponse("Staging authentication required.", status=401)
                response["WWW-Authenticate"] = 'Basic realm="Aastha Private Staff Review"'
                response["X-Robots-Tag"] = "noindex, nofollow"
                response["Cache-Control"] = "no-store"
                return response

        lock_admin = bool(getattr(django_settings, "AASTHA_STAFF_REVIEW_LOCK_ADMIN", False))
        if lock_admin and (
            path == "/admin"
            or path.startswith("/admin/")
            or path == "/django-admin"
            or path.startswith("/django-admin/")
        ):
            response = HttpResponse(
                "CMS admin access is disabled on the private clinic staff review environment.",
                status=403,
                content_type="text/plain; charset=utf-8",
            )
            response["X-Robots-Tag"] = "noindex, nofollow"
            response["Cache-Control"] = "no-store"
            return response

        return self.get_response(request)


class StagingRobotsMiddleware:
    """Keep development and Render staging hosts out of search indexes.

    A Render service can accidentally be configured as ``PUBLIC_SITE_URL``
    during staging. Temporary ``*.onrender.com`` hosts must nevertheless remain
    non-indexable; only the clinic's final custom domain may be public.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        host = request.get_host().split(":", 1)[0].lower()
        is_render_host = host.endswith(".onrender.com")
        if django_settings.DEBUG or is_render_host or not (
            django_settings.PUBLIC_SITE_HOST
            and host == django_settings.PUBLIC_SITE_HOST
        ):
            response["X-Robots-Tag"] = "noindex, nofollow"
        return response


class StudioV4ClinicalAssetHoldMiddleware:
    """Protect direct result-image URLs across release and renderer rollback."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        static_prefix = django_settings.STATIC_URL.rstrip("/") + "/"
        path = request.path_info
        hold_clinical = getattr(django_settings, "STUDIO_V4_HOLD_CLINICAL_RESULTS", False)
        hold_clinical = hold_clinical or getattr(django_settings, "STUDIO_V4_RELEASE", False)
        if hold_clinical and path.startswith(static_prefix + "images/clinical-results/"):
            return HttpResponse(status=404, headers={"Cache-Control": "no-store"})
        if path.startswith(static_prefix + "images/studio-v4-avatar/") and not (
            getattr(django_settings, "STUDIO_V4_RELEASE", False)
            and getattr(django_settings, "STUDIO_V4_DERMA_DEW", False)
        ):
            return HttpResponse(status=404, headers={"Cache-Control": "no-store"})
        if path.startswith(static_prefix + "images/studio-v4-contextual/") and not getattr(
            django_settings, "STUDIO_V4_CONTEXTUAL_PHOTOS", False
        ):
            return HttpResponse(status=404, headers={"Cache-Control": "no-store"})
        return self.get_response(request)


class HeldPublicAreaMiddleware:
    """Return a real 404 before canonical or Wagtail redirects can intervene."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if getattr(django_settings, "HOLD_PUBLIC_AREA_ROUTES", False) and is_held_public_area_path(request.path_info):
            from .studio_v4_cinematic import enabled as private_review
            from .views import page_not_found

            if not private_review(request):
                response = page_not_found(request, Http404("Page not found"))
                response["X-Robots-Tag"] = "noindex, nofollow"
                response["Cache-Control"] = "no-store"
                return response
        return self.get_response(request)


class CanonicalHostRedirectMiddleware:
    """Redirect approved alternate custom hosts to the canonical public origin.

    This middleware is deliberately opt-in through ``CANONICAL_REDIRECT_HOSTS``.
    Render aliases are never redirected: they must remain available for health
    checks, deployment verification and rollback while carrying ``noindex``.
    HTTP 308 preserves the request method if an old-domain form URL is followed.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        public_url = django_settings.PUBLIC_SITE_URL
        public_host = django_settings.PUBLIC_SITE_HOST
        redirect_hosts = django_settings.CANONICAL_REDIRECT_HOSTS
        host = request.get_host().split(":", 1)[0].lower()

        should_redirect = bool(
            public_url
            and public_host
            and not public_host.endswith(".onrender.com")
            and host in redirect_hosts
            and host != public_host
            and not host.endswith(".onrender.com")
        )
        if not should_redirect:
            return self.get_response(request)

        response = HttpResponse(status=308)
        response["Location"] = f"{public_url}{request.get_full_path()}"
        response["Cache-Control"] = "public, max-age=3600"
        return response


class SmartTokenMiddleware:
    """Resolve global content tokens in final public HTML.

    Resolving at response level means tokens work consistently in rich text,
    headings, buttons, imported HTML and reusable sections. Admin screens are
    intentionally skipped so editors continue to see the token itself.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if (
            request.path.startswith("/admin/")
            or getattr(response, "streaming", False)
            or response.status_code >= 400
            or "text/html" not in response.get("Content-Type", "")
        ):
            return response

        settings = SiteSettings.for_request(request)
        content = response.content.decode(response.charset)
        for token, replacement in settings.smart_tokens().items():
            content = content.replace(
                "{{ " + token + " }}",
                str(replacement),
            )
            content = content.replace(
                "{{" + token + "}}",
                str(replacement),
            )
        response.content = content.encode(response.charset)
        if response.has_header("Content-Length"):
            response["Content-Length"] = len(response.content)
        return response
