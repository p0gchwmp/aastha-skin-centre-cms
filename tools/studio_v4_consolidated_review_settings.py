"""Loopback private owner review on a COPY of the sanitized fixture.

Not a production settings module. Media approvals and host gates are inherited.
"""
from tools.studio_v4_selected_articles_settings import *

DATABASES = {'default': {'ENGINE': 'django.db.backends.sqlite3', 'NAME': BASE_DIR / 'audit-artifacts/release-consolidation-2026-11-18/private-preview.sqlite3'}}
MEDIA_ROOT = BASE_DIR / 'audit-artifacts/release-consolidation-2026-11-18/stage/media'
ALLOWED_HOSTS = ['127.0.0.1', 'localhost']
