import os

from tools.studio_v3_review_settings import *
STUDIO_V4_LOCAL_REVIEW = True
STATIC_ROOT = BASE_DIR / 'audit-artifacts/studio-v4-runtime/staticfiles'
STUDIO_V4_CREATIVE_REVIEW = os.environ.get("AASTHA_STUDIO_V4_CREATIVE_REVIEW") == "1"
STUDIO_V4_ARTWORK_REVIEW = os.environ.get("AASTHA_STUDIO_V4_ARTWORK_REVIEW") == "1"
