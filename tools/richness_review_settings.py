"""Separate assets and loopback selection for the sitewide review."""
from tools.complete_review_settings import *  # noqa: F403

RICHNESS_LOCAL_REVIEW = True
COMPLETE_DEFAULT_VARIANT = "richness"
STATIC_ROOT = BASE_DIR / "audit-artifacts/richness-runtime/staticfiles"
