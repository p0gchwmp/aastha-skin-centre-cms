"""Build review-only renditions from unmodified owner-selected source files."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from shutil import copy2
from struct import unpack_from

from PIL import Image, ImageDraw, ImageFont

STUDIES = (
    ("P01", "The Architecture of a Strand", "the-architecture-of-a-strand", "Hair & scalp", "78a6a54bee79e49ba8d8a4dfd53d34f3eec5e897bb9deea62545d27ae6b08524",
     "35a57792dbcdf6351ce704b8f2a04e6425c493db8f9991879f838dbe62560522"),
    ("P02", "What Remains", "what-remains", "Post-acne dark marks", "5d8994253af274e758675284789ecc670d99dba7d4d93b388d10cf7ed794d91c",
     "aff6386cbdba956f6767950a956a7033e3d3095b06cc42ea5fe71a12c986a815"),
    ("P03", "The Unfolding Folio", "the-unfolding-folio", "Acne scar treatment", "c70f6cae83d3ade07e2da04d9232e1e38d316381a493bf313de5b06105e1a24e", "833191daf43971fec6bbec5ddd2e0b001f35d3b4174bfae2d3f588658183fa0c"),
)
WIDTHS = (360, 540, 640, 760, 1086)
RECORDS = (
    "p01-selection-and-rights-record.md", "p02-selection-and-rights-record.md",
    "strand-critique-and-generation-record.md", "strand-refinement-review-and-edit-record.md",
    "what-remains-critique-and-generation-record.md", "what-remains-refinement-review-and-edit-record.md",
    "the-unfolding-folio-critique-and-generation-record.md", "the-unfolding-folio-refinement-review-and-edit-record.md",
)


def manifests(data):
    offset = 8
    while offset + 12 <= len(data):
        length, label = unpack_from(">I4s", data, offset)
        if label == b"caBX":
            yield data[offset + 8:offset + 8 + length]
        if label == b"IEND":
            break
        offset += length + 12


def prepare(source, output):
    collection = output / "collection"
    artwork = output / "artwork"
    for directory in (collection, artwork):
        directory.mkdir(parents=True, exist_ok=True)
    font_file = Path(__file__).resolve().parents[2] / "home/static/fonts/bricolage-grotesque-latin-variable.ttf"
    sheet = Image.new("RGB", (1470, 875), "#f1e8d8")
    draw = ImageDraw.Draw(sheet)
    heading = ImageFont.truetype(str(font_file), 55)
    label = ImageFont.truetype(str(font_file), 27)
    caption = ImageFont.truetype(str(font_file), 21)
    draw.text((44, 37), "Three symbolic studies", font=heading, fill="#202e28")
    draw.text((44, 107), "Aastha Studio V4 • Creative placement review", font=caption, fill="#49413a")
    results = []
    for index, (key, title, stem, context, selected_hash, original_hash) in enumerate(STUDIES):
        x = 44 + index * 474
        entry = {"id": key, "title": title, "context": context, "sources": {}, "web_renditions": []}
        for kind, expected in (("master", original_hash), ("refined", selected_hash)):
            path = source / f"{stem}-{kind}.png"
            data = path.read_bytes()
            digest = sha256(data).hexdigest()
            assert digest == expected, (path, digest)
            chunks = list(manifests(data))
            assert chunks and any(b"c2pa" in chunk.lower() for chunk in chunks), path
            copy2(path, collection / path.name)
            assert sha256((collection / path.name).read_bytes()).hexdigest() == digest
            with Image.open(path) as image:
                image.load()
                assert image.size == (1086, 1448) and image.mode == "RGB", path
                entry["sources"][kind] = {
                    "file": path.name, "width": image.width, "height": image.height,
                    "mode": image.mode, "sha256": digest, "bytes": len(data),
                    "embedded_c2pa_chunks": [sha256(chunk).hexdigest() for chunk in chunks],
                }
                if kind == "refined":
                    sheet.paste(image.resize((434, 579), Image.Resampling.LANCZOS), (x, 164))
                    for width in WIDTHS:
                        resized = image.resize((width, round(width * 4 / 3)), Image.Resampling.LANCZOS)
                        out = artwork / f"{key.lower()}-{width}.webp"
                        resized.save(out, "WEBP", quality=81, method=6)
                        entry["web_renditions"].append({"file": out.name, "width": width,
                                                        "height": resized.height, "bytes": out.stat().st_size,
                                                        "sha256": sha256(out.read_bytes()).hexdigest()})
                        if key == "P03" and width != 1086:
                            mobile = out.with_suffix(".avif")
                            resized.save(mobile, "AVIF", quality=47, speed=5)
                            entry["web_renditions"].append({"file": mobile.name, "width": width,
                                                            "height": resized.height, "bytes": mobile.stat().st_size,
                                                            "sha256": sha256(mobile.read_bytes()).hexdigest()})
        draw.text((x, 762), title, font=label, fill="#202e28")
        draw.text((x, 805), f"{key}  /  {context}", font=caption, fill="#49413a")
        results.append(entry)
    sheet.save(output / "collection-sheet.jpg", quality=92, subsampling=0)
    for filename in RECORDS:
        copy2(source / filename, collection / filename)
    (output / "provenance.json").write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    prepare(args.source, args.output)
