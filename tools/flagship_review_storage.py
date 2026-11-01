"""Strict review storage with six explicit, pre-existing prototype alias repairs.

Direction 1/2 referenced these names, which never existed in the asset tree.
Map only those old decorative aliases to their existing approved illustrations;
leave the archived templates and every other manifest lookup untouched.
This backend is used by isolated local review settings only.
"""
from whitenoise.storage import CompressedManifestStaticFilesStorage


class FlagshipReviewStaticStorage(CompressedManifestStaticFilesStorage):
    aliases = {
        "laser": "advanced-laser-care",
        "hair": "hair-scalp-care",
        "scars": "scars-texture-skin-quality",
        "pigmentation": "pigmentation-care",
        "dermatosurgery": "minor-dermatosurgery",
        "ageing": "skin-quality-ageing",
    }

    def url(self, name, force=False):
        for old, current in self.aliases.items():
            if name == f"images/visual-cues/{old}-512.webp":
                name = f"images/visual-cues/{current}-512.webp"
                break
        return super().url(name, force=force)
