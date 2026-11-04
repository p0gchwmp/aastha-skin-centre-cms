"""Isolated public fixture only, with compressed HTML and strict static delivery."""
from tools.flagship_review_settings import *  # noqa: F403
COMPLETE_LOCAL_REVIEW=True
COMPLETE_PAGE_FAMILIES=('doctor','treatment','directory','journal','article','location','locations','booking','contact','about','utility')
STATIC_ROOT=BASE_DIR/'audit-artifacts/complete-runtime/staticfiles'
MIDDLEWARE=['django.middleware.gzip.GZipMiddleware',*MIDDLEWARE]
