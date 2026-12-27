"""Private-review contextual photography delivery. Never public or clinical proof."""
from pathlib import Path

from django.conf import settings
from django.http import FileResponse, Http404

from home.studio_v4_cinematic import enabled as cinematic_enabled

WIDTHS = (360, 640, 960, 1280)

PHOTOS = {
    "scalp-exam": {
        "title": "Scalp examination",
        "alt": "Gloved clinician hands examining dark hair and scalp with a magnifying dermatoscope; illustrative clinical context, not Aastha staff or equipment.",
        "width": 1280,
        "height": 1920,
        "object_position": "50% 38%",
    },
    "skin-exam": {
        "title": "Clinical skin assessment",
        "alt": "Gloved clinician hands examining skin through a handheld magnifying dermatoscope; illustrative assessment context, not a specific diagnosis.",
        "width": 1280,
        "height": 854,
        "object_position": "50% 45%",
    },
    "moisturizer-hands": {
        "title": "Gentle barrier care",
        "alt": "Hands gently smoothing unbranded moisturizing cream onto skin in natural light; illustrative daily barrier care, not a diagnosis.",
        "width": 1280,
        "height": 1920,
        "object_position": "50% 52%",
    },
    "cream-application": {
        "title": "Daily sun protection and skincare",
        "alt": "Close-up of hands applying unbranded protective skincare cream in warm light; illustrative daily sun-protection and skincare context.",
        "width": 1280,
        "height": 1918,
        "object_position": "50% 46%",
    },
    "skin-texture-natural": {
        "title": "Natural skin texture",
        "alt": "Natural close-up detail of unretouched medium-deep human skin texture in daylight; illustrative skin surface, not a patient or treatment result.",
        "width": 1280,
        "height": 1920,
        "object_position": "50% 50%",
    },
    "serum-dropper": {
        "title": "Aesthetic skincare planning",
        "alt": "Minimalist glass dropper applying clear skincare serum onto an open palm; illustrative aesthetic skincare context.",
        "width": 1280,
        "height": 1918,
        "object_position": "50% 28%",
    },
    "topical-tube": {
        "title": "Topical dermatological care",
        "alt": "Hands applying unbranded topical cream from a plain white tube onto skin; illustrative dermatological skincare context.",
        "width": 1280,
        "height": 1920,
        "object_position": "50% 50%",
    },
    "hair-brush-care": {
        "title": "Everyday hair care",
        "alt": "Close-up of a hand gently brushing natural dark brown hair; illustrative hair-care context, not a treatment outcome.",
        "width": 1280,
        "height": 878,
        "object_position": "50% 50%",
    },
}

# Meaningful subject-key mapping for Atlas, Treatment Collection, and editorial guide covers.
# 'laser' intentionally maps to None so it uses a clean text-and-icon plate until authentic
# Aastha clinic equipment photography is supplied.
SUBJECT_CONTEXT_MAP = {
    "acne": "topical-tube",
    "pigment": "cream-application",
    "hair": "scalp-exam",
    "medical": "moisturizer-hands",
    "aesthetic": "serum-dropper",
    "laser": None,
}


def contextual_photo(key):
    data = PHOTOS.get(key)
    if not data:
        return None
    return {
        "key": key,
        "title": data["title"],
        "alt": data["alt"],
        "width": data["width"],
        "height": data["height"],
        "object_position": data["object_position"],
        "src": f"/__contextual-photo/{key}-640.webp",
        "srcset": ", ".join(f"/__contextual-photo/{key}-{w}.webp {w}w" for w in WIDTHS),
    }


def subject_photo(subject_key):
    photo_key = SUBJECT_CONTEXT_MAP.get(subject_key)
    if not photo_key:
        return None
    photo = contextual_photo(photo_key)
    if photo:
        photo["subject_key"] = subject_key
    return photo


def serve_contextual_photo(request, key, width):
    if not cinematic_enabled(request) or key not in PHOTOS or width not in WIDTHS:
        raise Http404
    root = Path(
        getattr(
            settings,
            "STUDIO_V4_CONTEXTUAL_PHOTO_ROOT",
            Path(settings.BASE_DIR) / "audit-artifacts/meaningful-imagery-review/renditions",
        )
    )
    file = root / f"{key}-{width}.webp"
    if not file.is_file():
        raise Http404
    response = FileResponse(file.open("rb"), content_type="image/webp")
    response["Cache-Control"] = "private, max-age=3600"
    response["X-Robots-Tag"] = "noindex, nofollow"
    return response
