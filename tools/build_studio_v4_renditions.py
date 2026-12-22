"""Build screen crops from the existing licensed Studio and Flagship artwork."""

from pathlib import Path
import argparse
import sys

from PIL import Image, ImageOps


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from home.studio_v4_photo_specs import SCREEN_RENDITIONS, STUDIO_PHOTOS

IMAGES = ROOT / "home/static/images"
CROPS = {
    "guide": (11 / 5, (360, 640, 960), (
        "skin-hand", "skin-daylight", "skin-texture", "cotton-detail",
        "comb-study", "notebook-study",
    )),
    "journal": (6 / 5, (400, 640, 960, 1280), (
        "skin-hand", "skin-daylight", "notebook-study",
    )),
    "journal-cut": (9 / 5, (360, 720), (
        "skin-hand", "skin-daylight", "skin-texture",
    )),
}


def build_release_styles(destination: Path | None = None):
    css = ROOT / "home/static/css"
    output = destination if destination is not None else css
    output.mkdir(parents=True, exist_ok=True)
    sources = ("studio.css", "studio-v3.css", "studio-v4.css", "studio-v4-creative.css", "studio-v4-design.css")
    combined = "\n".join((css / name).read_text(encoding="utf-8") for name in sources)
    (output / "studio-v4-release-bundle.css").write_text(combined, encoding="utf-8")
    # A single stylesheet request for the explicitly private review, without altering the public bundle.
    (output / "studio-v4-cinematic-bundle.css").write_text(
        combined + "\n" + (css / "studio-v4-cinematic.css").read_text(encoding="utf-8"), encoding="utf-8"
    )
    (output / "studio-v4-atlas-bundle.css").write_text(
        combined + "\n" + (css / "studio-v4-cinematic.css").read_text(encoding="utf-8")
        + "\n" + (css / "studio-v4-atlas.css").read_text(encoding="utf-8"), encoding="utf-8"
    )
    (output / "studio-v4-clinical-folio-bundle.css").write_text(
        combined + "\n" + (css / "studio-v4-cinematic.css").read_text(encoding="utf-8")
        + "\n" + (css / "studio-v4-clinical-folio.css").read_text(encoding="utf-8"), encoding="utf-8"
    )
    (output / "studio-v4-visual-pilots-bundle.css").write_text(
        combined + "\n" + (css / "studio-v4-cinematic.css").read_text(encoding="utf-8")
        + "\n" + (css / "studio-v4-atlas.css").read_text(encoding="utf-8")
        + "\n" + (css / "studio-v4-visual-pilots.css").read_text(encoding="utf-8"), encoding="utf-8"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--release", action="store_true", help="Build the public renderer's screen renditions.")
    args = parser.parse_args()
    output = IMAGES / "studio-v4-renditions"
    output.mkdir(exist_ok=True)
    if args.release:
        build_release_styles()
    frames = SCREEN_RENDITIONS if args.release else CROPS
    for frame, (aspect, widths, photos) in frames.items():
        for photo in photos:
            folder = "studio" if photo in STUDIO_PHOTOS else "flagship"
            with Image.open(IMAGES / folder / f"{photo}-1280.webp") as image:
                for width in widths:
                    ratio = aspect or image.width / image.height
                    crop = ImageOps.fit(image, (width, round(width / ratio)), Image.Resampling.LANCZOS)
                    crop.save(output / f"{photo}-{frame}-{width}.webp", quality=79, method=6)


if __name__ == "__main__":
    main()
