"""Production-like delivery of an explicitly private local art-direction candidate."""
from aastha_cms.settings.quality import *

STUDIO_V4_RELEASE = True
STUDIO_V4_CINEMATIC_REVIEW = True
STUDIO_V4_CINEMATIC_ASSET_ROOT = BASE_DIR / "audit-artifacts/completion-batch-5/artwork/renditions"
STUDIO_V4_DERMA_DEW = False
ALLOWED_HOSTS = ["127.0.0.1", "localhost", "testserver"]
