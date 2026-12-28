"""Loopback private owner review on a COPY of the sanitized fixture.

Not a production settings module. Media approvals and host gates are inherited.
"""
from tools.studio_v4_selected_articles_settings import *

DATABASES = {'default': {'ENGINE': 'django.db.backends.sqlite3', 'NAME': BASE_DIR / 'audit-artifacts/release-consolidation-2026-11-18/private-preview.sqlite3'}}
MEDIA_ROOT = BASE_DIR / 'audit-artifacts/release-consolidation-2026-11-18/stage/media'
ALLOWED_HOSTS = ['127.0.0.1', 'localhost']

# Prevent normal browser sessions from caching stale loopback review HTML across local restarts.
class _NoCacheReviewHtmlMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
    def __call__(self, request):
        response = self.get_response(request)
        if 'text/html' in (response.get('Content-Type') or ''):
            response['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
            response['Pragma'] = 'no-cache'
        return response

MIDDLEWARE = list(MIDDLEWARE) + ['tools.studio_v4_consolidated_review_settings._NoCacheReviewHtmlMiddleware']
