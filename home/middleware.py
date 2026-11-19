"""Small response helpers shared by every public page."""

from __future__ import annotations

from django.conf import settings as django_settings
from django.http import Http404, HttpResponse

from .local_search import is_held_public_area_path
from .models import SiteSettings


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
