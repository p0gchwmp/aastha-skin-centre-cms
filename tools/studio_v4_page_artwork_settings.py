"""Isolated loopback page-artwork review. Never connects to a hosted database."""
from tools.studio_v4_visual_pilots_settings import *

STUDIO_V4_PAGE_ARTWORK_REVIEW = True
STUDIO_V4_PAGE_ARTWORK_ROOT = BASE_DIR / 'audit-artifacts/page-artwork-studies/artwork'
DATABASES = {'default': {'ENGINE': 'django.db.backends.sqlite3', 'NAME': BASE_DIR / 'audit-artifacts/page-artwork-studies/review.sqlite3'}}
MEDIA_ROOT = BASE_DIR / 'audit-artifacts/page-artwork-studies/media'
STATIC_ROOT = BASE_DIR / 'audit-artifacts/page-artwork-studies/staticfiles'
