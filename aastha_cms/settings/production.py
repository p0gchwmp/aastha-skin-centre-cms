from .base import *

DEBUG = False
SECRET_KEY = os.environ["SECRET_KEY"]
MIDDLEWARE[1:1] = [
    "home.middleware.StagingAccessRestrictionMiddleware",
    "home.middleware.HeldPublicAreaMiddleware",
    "home.middleware.StudioV4ClinicalAssetHoldMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.middleware.gzip.GZipMiddleware",
]
ALLOWED_HOSTS = [
    host.strip()
    for host in os.environ.get(
        "ALLOWED_HOSTS",
        ".onrender.com,aasthaskincentre.in,www.aasthaskincentre.in",
    ).split(",")
    if host.strip()
]
CSRF_TRUSTED_ORIGINS = [
    origin.strip()
    for origin in os.environ.get(
        "CSRF_TRUSTED_ORIGINS",
        "https://*.onrender.com,https://aasthaskincentre.in,"
        "https://www.aasthaskincentre.in",
    ).split(",")
    if origin.strip()
]
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"
SECURE_HSTS_SECONDS = int(os.environ.get("SECURE_HSTS_SECONDS", "31536000"))
SECURE_HSTS_INCLUDE_SUBDOMAINS = False
SECURE_HSTS_PRELOAD = False
X_FRAME_OPTIONS = "SAMEORIGIN"

# ManifestStaticFilesStorage is recommended in production, to prevent
# outdated JavaScript / CSS assets being served from cache
# (e.g. after a Wagtail upgrade).
# See https://docs.djangoproject.com/en/6.0/ref/contrib/staticfiles/#manifeststaticfilesstorage
STORAGES["staticfiles"]["BACKEND"] = (
    "whitenoise.storage.CompressedManifestStaticFilesStorage"
)

try:
    from .local import *
except ImportError:
    pass

# Public renderer switches are owned by the deployment environment.
STUDIO_V4_RELEASE = os.environ.get("AASTHA_STUDIO_V4") == "1"
STUDIO_V4_PREMIUM_MOTION = os.environ.get("AASTHA_STUDIO_V4_PREMIUM_MOTION") == "1"
STUDIO_V4_CONTEXTUAL_PHOTOS = os.environ.get("AASTHA_STUDIO_V4_CONTEXTUAL_PHOTOS") == "1"
STUDIO_V4_DERMA_DEW = os.environ.get("AASTHA_STUDIO_V4_DERMA_DEW") == "1"
STAGING_BASIC_AUTH_USER = os.environ.get("STAGING_BASIC_AUTH_USER", "").strip()
STAGING_BASIC_AUTH_PASSWORD = os.environ.get("STAGING_BASIC_AUTH_PASSWORD", "").strip()

# Phase 10.4B — Private Staff Review & Disposable Staging switches (ALL strictly OFF by default).
AASTHA_STAFF_REVIEW_MODE = os.environ.get("AASTHA_STAFF_REVIEW_MODE") == "1"
AASTHA_STAFF_REVIEW_FEEDBACK = (
    os.environ.get("AASTHA_STAFF_REVIEW_FEEDBACK") == "1" or AASTHA_STAFF_REVIEW_MODE
)
AASTHA_STAFF_REVIEW_LOCK_ADMIN = (
    os.environ.get("AASTHA_STAFF_REVIEW_LOCK_ADMIN") == "1"
    or (AASTHA_STAFF_REVIEW_MODE and os.environ.get("AASTHA_ALLOW_STAGING_ADMIN") != "1")
)
AASTHA_STAFF_REVIEW_INTERCEPT_COMMS = (
    os.environ.get("AASTHA_STAFF_REVIEW_INTERCEPT_COMMS") == "1" or AASTHA_STAFF_REVIEW_MODE
)
AASTHA_STAFF_REVIEW_RELEASE_ID = (
    os.environ.get("AASTHA_RELEASE_ID", "").strip()
    or os.environ.get("RENDER_GIT_COMMIT", "").strip()[:12]
    or "local-review"
)
AASTHA_DISPOSABLE_STAGING_DB = os.environ.get("AASTHA_DISPOSABLE_STAGING_DB") == "1"

# Zero-cost sanitised disposable SQLite DB for temporary staff review when no Postgres DATABASE_URL is configured.
if AASTHA_DISPOSABLE_STAGING_DB and not os.environ.get("DATABASE_URL", "").strip():
    _disposable_db_path = Path(
        os.environ.get("AASTHA_DISPOSABLE_DB_PATH", "/tmp/aastha-staff-review.sqlite3")
    )
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": _disposable_db_path,
        }
    }
    MEDIA_ROOT = Path(os.environ.get("MEDIA_ROOT", "/tmp/aastha-staff-review-media"))

# Hard safety interlocks for private staff review: NEVER public, NEVER reception capture, NEVER unreviewed clinical answers.
if AASTHA_STAFF_REVIEW_MODE:
    PUBLIC_SITE_URL = ""
    PUBLIC_SITE_HOST = ""
    CANONICAL_REDIRECT_HOSTS = set()
    AASTHA_ENABLE_RECEPTION_CAPTURE = False
    AASTHA_ALLOW_UNREVIEWED_EDUCATION = False

COMPLETE_LOCAL_REVIEW = False
FLAGSHIP_LOCAL_REVIEW = False
EDITORIAL_PROTOTYPE_QUERIES = False
STUDIO_V4_CINEMATIC_REVIEW = False
STUDIO_V4_ATLAS_REVIEW = False
STUDIO_V4_FOLIO_REVIEW = False
STUDIO_V4_HOLD_CLINICAL_RESULTS = True
HOLD_PUBLIC_AREA_ROUTES = True
AASTHA_REQUIRE_GUARDED_CMS_INITIALIZATION = True

if STUDIO_V4_DERMA_DEW:
    STATICFILES_DIRS = [*STATICFILES_DIRS, BASE_DIR / "tools/studio_v4_character_static"]
if STUDIO_V4_CONTEXTUAL_PHOTOS:
    STATICFILES_DIRS = [*STATICFILES_DIRS, BASE_DIR / "tools/studio_v4_contextual_static"]
