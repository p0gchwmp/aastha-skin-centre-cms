"""Private editorial candidates for the local cinematic art-direction review."""
from pathlib import Path

from django.conf import settings
from django.http import FileResponse, Http404

SUBJECTS = {
    "acne": ("Relief and space", "An original charcoal ceramic relief on a wine-coloured ground."),
    "pigment": ("Colour in suspension", "An original suspended pigment and paper composition."),
    "hair": ("A line becomes a field", "An original installation of dark silk threads."),
    "medical": ("Soft structure", "An original sculpture of folded fabric."),
    "laser": ("Incident plane", "An original cast-glass sculpture illuminated by a plane of light."),
    "aesthetic": ("The considered fold", "An original sculptural ribbon composition."),
}
WIDTHS = (360, 640, 700, 800, 960, 1120)


def enabled(request):
    return bool(
        request
        and getattr(settings, "STUDIO_V4_CINEMATIC_REVIEW", False)
        and request.get_host().split(":")[0].lower() in {"localhost", "127.0.0.1", "testserver"}
        and not request.path.startswith("/admin/")
    )


def editorial_image(key):
    if key not in SUBJECTS:
        return None
    title, alt = SUBJECTS[key]
    return {
        "key": key, "title": title, "alt": alt,
        "src": f"/__cinematic-review/{key}-640.webp",
        "srcset": ", ".join(f"/__cinematic-review/{key}-{width}.webp {width}w" for width in WIDTHS),
    }


def serve_candidate(request, key, width):
    if not enabled(request) or key not in SUBJECTS or width not in WIDTHS:
        raise Http404
    root = Path(settings.STUDIO_V4_CINEMATIC_ASSET_ROOT)
    file = root / f"{key}-{width}.webp"
    if not file.is_file():
        raise Http404
    response = FileResponse(file.open("rb"), content_type="image/webp")
    response["Cache-Control"] = "private, max-age=3600"
    response["X-Robots-Tag"] = "noindex, nofollow"
    return response
