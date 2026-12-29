"""Asset collection with no usable database or production settings import."""

from .base import *

DEBUG = False
SECRET_KEY = "local-artifact-collection-only"
DATABASES = {"default": {"ENGINE": "django.db.backends.dummy"}}
STATIC_ROOT = Path(os.environ["AASTHA_ARTIFACT_STATIC_ROOT"])
STORAGES["staticfiles"]["BACKEND"] = "whitenoise.storage.CompressedManifestStaticFilesStorage"

if os.environ.get("AASTHA_ARTIFACT_INCLUDE_DERMA_DEW") == "1":
    STATICFILES_DIRS = [*STATICFILES_DIRS, BASE_DIR / "tools/studio_v4_character_static"]
if os.environ.get("AASTHA_ARTIFACT_INCLUDE_CONTEXTUAL_PHOTOS") == "1":
    STATICFILES_DIRS = [*STATICFILES_DIRS, BASE_DIR / "tools/studio_v4_contextual_static"]
