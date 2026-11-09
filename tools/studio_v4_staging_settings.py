"""Production settings for a disposable, loopback-only PostgreSQL rehearsal."""
from urllib.parse import urlsplit

import dj_database_url
from django.core.exceptions import ImproperlyConfigured

from aastha_cms.settings.production import *  # noqa: F403

stage_url = os.environ.get("STUDIO_V4_STAGE_DATABASE_URL", "")
stage_database = urlsplit(stage_url)
if (
    stage_database.scheme not in {"postgres", "postgresql"}
    or stage_database.hostname != "127.0.0.1"
    or stage_database.path != "/aastha_studio_v4_stage"
    or stage_database.query
    or stage_database.fragment
):
    raise ImproperlyConfigured(
        "Studio V4 staging requires a dedicated loopback PostgreSQL database."
    )

stage_root = os.environ.get("STUDIO_V4_STAGE_ROOT", "")
if not stage_root or not Path(stage_root).is_absolute():
    raise ImproperlyConfigured("Set STUDIO_V4_STAGE_ROOT to an absolute rehearsal path.")

DATABASES = {"default": dj_database_url.parse(stage_url)}
STATIC_ROOT = Path(stage_root) / "staticfiles"
MEDIA_ROOT = Path(stage_root) / "media"
ALLOWED_HOSTS = ["127.0.0.1", "localhost"]
CSRF_TRUSTED_ORIGINS = []
PUBLIC_SITE_URL = ""
PUBLIC_SITE_HOST = ""
CANONICAL_REDIRECT_HOSTS = []
EMAIL_BACKEND = "django.core.mail.backends.dummy.EmailBackend"

# Local HTTP transport. A hosted rehearsal must keep production HTTPS controls.
SECURE_SSL_REDIRECT = False
