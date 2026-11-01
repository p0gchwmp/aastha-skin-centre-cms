"""Loopback, production-style static delivery; uses only the disposable review DB."""
from tools.v5_review_settings import *  # noqa: F403

DEBUG = False
FLAGSHIP_LOCAL_REVIEW = True
STATIC_ROOT = BASE_DIR / "audit-artifacts" / "flagship-runtime" / "staticfiles"
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "tools.flagship_review_storage.FlagshipReviewStaticStorage"},
}
WHITENOISE_AUTOREFRESH = False
WHITENOISE_USE_FINDERS = False
