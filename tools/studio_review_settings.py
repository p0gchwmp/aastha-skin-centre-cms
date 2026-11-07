"""Protected local candidate: isolated fixture, no public renderer promotion."""
from tools.care_review_settings import *  # noqa: F403
STUDIO_LOCAL_REVIEW = True
COMPLETE_DEFAULT_VARIANT = 'studio'
CARE_DEFAULT_HOME = False
STATIC_ROOT = BASE_DIR / 'audit-artifacts/studio-runtime/staticfiles'

