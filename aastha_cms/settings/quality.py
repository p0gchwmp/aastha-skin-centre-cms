"""Production-like settings for local browser quality audits.

The quality server uses WhiteNoise, compressed manifest assets and DEBUG=False
so Lighthouse measures the same delivery path as production. HTTPS-only cookie
and redirect settings are relaxed solely because the ephemeral CI server binds
to local HTTP. Server exceptions are logged to the CI console for diagnosis.
"""

import os

os.environ.setdefault("SECRET_KEY", "quality-gate-only-not-for-production")

from .production import *  # noqa: F403, E402

DEBUG = False
ALLOWED_HOSTS = [
    "127.0.0.1",
    "localhost",
    "testserver",
    "staging.onrender.com",
    "aastha-skin-centre-cms.onrender.com",
    "aasthaskincentre.in",
    "www.aasthaskincentre.in",
    "aastha-editorial-cms-staging.onrender.com",
]
CSRF_TRUSTED_ORIGINS = [
    "http://127.0.0.1:8000",
    "https://staging.onrender.com",
    "https://aastha-skin-centre-cms.onrender.com",
    "https://aasthaskincentre.in",
    "https://www.aasthaskincentre.in",
    "https://aastha-editorial-cms-staging.onrender.com",
]
SECURE_SSL_REDIRECT = False
SESSION_COOKIE_SECURE = False
CSRF_COOKIE_SECURE = False
SECURE_HSTS_SECONDS = 0

# Ephemeral CI fixtures use the older fixture setup commands on SQLite.
AASTHA_REQUIRE_GUARDED_CMS_INITIALIZATION = False
STUDIO_V4_HOLD_CLINICAL_RESULTS = False

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
        },
    },
    "loggers": {
        "django": {
            "handlers": ["console"],
            "level": "INFO",
            "propagate": False,
        },
        "django.request": {
            "handlers": ["console"],
            "level": "ERROR",
            "propagate": False,
        },
    },
}
