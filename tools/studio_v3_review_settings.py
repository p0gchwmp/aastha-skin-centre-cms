from tools.studio_review_settings import *  # noqa: F403
STUDIO_V3_LOCAL_REVIEW = True
STATIC_ROOT = BASE_DIR / 'audit-artifacts/studio-v3-runtime/staticfiles'
ROOT_URLCONF = 'tools.studio_v3_urls'
