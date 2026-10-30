"""Loopback-only V5 review with disposable CMS data; never loads local.py."""
from aastha_cms.settings.base import *  # noqa: F403

REVIEW_RUNTIME = BASE_DIR / "audit-artifacts" / "v5-runtime"
REVIEW_RUNTIME.mkdir(parents=True, exist_ok=True)
DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": REVIEW_RUNTIME / "review.sqlite3"}}
MEDIA_ROOT = REVIEW_RUNTIME / "media"
SECRET_KEY = "v5-disposable-local-review-only"
DEBUG = True
# Match quality.py's simulated hosts for existing redirect/robots contracts.
# The review server itself must still bind only to 127.0.0.1.
ALLOWED_HOSTS = [
    "127.0.0.1", "localhost", "testserver", "staging.onrender.com",
    "aastha-skin-centre-cms.onrender.com", "aasthaskincentre.in",
    "www.aasthaskincentre.in", "aastha-editorial-cms-staging.onrender.com",
]
EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
PUBLIC_SITE_URL = ""
WAGTAILADMIN_BASE_URL = "http://127.0.0.1:8005"
