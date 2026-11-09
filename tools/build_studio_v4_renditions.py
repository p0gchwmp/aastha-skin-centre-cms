"""Build screen crops from the existing licensed Studio and Flagship artwork."""

from pathlib import Path

from PIL import Image, ImageOps


IMAGES = Path(__file__).resolve().parents[1] / "home/static/images"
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


def main():
    output = IMAGES / "studio-v4-renditions"
    output.mkdir(exist_ok=True)
    for frame, (aspect, widths, photos) in CROPS.items():
        for photo in photos:
            folder = "studio" if photo in {"comb-study", "notebook-study"} else "flagship"
            with Image.open(IMAGES / folder / f"{photo}-1280.webp") as image:
                for width in widths:
                    crop = ImageOps.fit(image, (width, round(width / aspect)), Image.Resampling.LANCZOS)
                    crop.save(output / f"{photo}-{frame}-{width}.webp", quality=79, method=6)


if __name__ == "__main__":
    main()
