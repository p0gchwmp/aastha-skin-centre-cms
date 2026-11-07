"""Care Edition review on an isolated public SQLite fixture and loopback only."""
from tools.richness_review_settings import *  # noqa: F403

CARE_LOCAL_REVIEW = True
CARE_DEFAULT_HOME = True
STATIC_ROOT = BASE_DIR / "audit-artifacts/care-runtime/staticfiles"
