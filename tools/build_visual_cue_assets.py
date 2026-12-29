#!/usr/bin/env python3
"""Build the approved 2026 clay artwork into responsive WebP assets.

The source set is kept at its supplied 1024px resolution. Render and local
builds generate the smaller files used by the site so cards never upscale a
thumbnail and browsers never need to download the full source JPEG.
"""

from __future__ import annotations

import argparse
from io import BytesIO
from pathlib import Path
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools._asset_hash_cache import (
    compute_input_fingerprint,
    entry_outputs_current,
    load_manifest,
    pillow_dependency_signature,
    save_manifest,
    sha256_file,
)

SOURCE_DIR = ROOT / "home" / "static_src" / "visual-cues" / "approved-2026"
MANIFEST_PATH = ROOT / "home" / "static_src" / "visual-cues" / "build-manifest.json"
OUTPUT_DIR = ROOT / "home" / "static" / "images" / "visual-cues"
SIZES = (64, 128, 256, 512)
ENCODE_CONFIG = {"sizes": list(SIZES), "format": "WEBP", "quality": 92, "method": 6, "flood_thresh": 28, "blur_radius": 0.65}

# Multiple semantic placements may deliberately share one approved artwork.
APPROVED_SOURCES = {
    "acne-care": "acne-care.jpg",
    "pigmentation-care": "pigmentation-care.jpg",
    "hair-scalp-care": "hair-scalp-care.jpg",
    "fungal-infection-care": "fungal-infection-care.jpg",
    "allergy-inflammatory-rashes": "allergy-inflammatory-rashes.jpg",
    "skin-quality-ageing": "skin-quality-ageing.jpg",
    "dermatologist-diagnosis": "dermatologist-diagnosis.jpg",
    "medical-experience": "medical-experience.jpg",
    "two-clinic-locations": "two-clinic-locations.jpg",
    "complete-care": "complete-care.jpg",
    "advanced-laser-care": "complete-care.jpg",
    "personalised-plan": "personalised-plan.jpg",
    "clinical-skin-care": "clinical-skin-care.jpg",
    "clinic-directions": "clinic-directions.jpg",
    "appointment-booking": "appointment-booking.jpg",
    "theme-dark": "theme-dark-v2.png",
    "theme-light": "theme-light-v2.png",
    # The specialist directory cues now reuse the same approved high-resolution
    # artwork family instead of the older miniature/emoji-like derivatives.
    "moles-growths-nails": "clinical-skin-care.jpg",
    "scars-texture-skin-quality": "acne-care.jpg",
    "childrens-dermatology": "dermatologist-diagnosis.jpg",
    "minor-dermatosurgery": "complete-care.jpg",
}


def _source_image(filename: str) -> Image.Image:
    path = SOURCE_DIR / filename
    if not path.is_file():
        raise FileNotFoundError(f"Missing approved visual-cue source: {path}")
    with Image.open(path) as image:
        source = ImageOps.exif_transpose(image).convert("RGBA")
    if source.size != (1024, 1024):
        raise ValueError(
            f"{filename} must be 1024x1024, received "
            f"{source.width}x{source.height}"
        )
    return source


def _remove_connected_white_canvas(source: Image.Image) -> Image.Image:
    """Remove only the white canvas connected to the image boundary.

    The illustrations contain legitimate ivory and white details, so a global
    colour-key would damage the subject. Flood filling from every edge removes
    the supplied studio canvas while preserving enclosed highlights.
    """
    if source.getchannel("A").getextrema()[0] == 0:
        return source

    flood = source.convert("RGB")
    key = (0, 255, 0)
    for seed in (
        (0, 0),
        (flood.width - 1, 0),
        (0, flood.height - 1),
        (flood.width - 1, flood.height - 1),
    ):
        if flood.getpixel(seed) == key:
            continue
        ImageDraw.floodfill(flood, seed, key, thresh=28)

    # Convert exact flood-fill green to an alpha mask using Pillow's native
    # image operations. This avoids a Python loop over every source pixel.
    difference = ImageChops.difference(flood, Image.new("RGB", flood.size, key))
    background = difference.convert("L").point(lambda value: 255 if value == 0 else 0)

    # A one-pixel soft matte removes the remaining white antialias halo without
    # eroding gold edges or transparent shadows.
    background = background.filter(ImageFilter.GaussianBlur(.65))
    alpha = ImageOps.invert(background)
    rendered = source.copy()
    rendered.putalpha(alpha)
    return rendered


def _webp_bytes(image: Image.Image) -> bytes:
    buffer = BytesIO()
    image.save(
        buffer,
        format="WEBP",
        quality=92,
        method=6,
    )
    return buffer.getvalue()


def _write_if_changed(path: Path, data: bytes) -> bool:
    if path.is_file() and path.read_bytes() == data:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return True


def build_assets(
    *,
    force: bool = False,
    source_dir: Path = SOURCE_DIR,
    output_dir: Path = OUTPUT_DIR,
    manifest_path: Path = MANIFEST_PATH,
    approved_sources: dict[str, str] | None = None,
    dependencies: dict[str, str] | None = None,
    encode_config: dict | None = None,
) -> list[Path]:
    """Generate the responsive approved set using deterministic SHA-256 content-hash caching."""
    sources_map = approved_sources if approved_sources is not None else APPROVED_SOURCES
    deps = dependencies if dependencies is not None else pillow_dependency_signature()
    cfg = encode_config if encode_config is not None else ENCODE_CONFIG
    sizes = tuple(cfg.get("sizes", SIZES))

    output_dir.mkdir(parents=True, exist_ok=True)
    expected_names: set[str] = set()
    changed: list[Path] = []
    source_cache: dict[str, Image.Image] = {}

    manifest = load_manifest(manifest_path)
    entries: dict[str, dict] = manifest.get("entries", {})
    new_entries: dict[str, dict] = {}
    generator_files = [Path(__file__).resolve(), (Path(__file__).resolve().parent / "_asset_hash_cache.py")]

    for slug, filename in sorted(sources_map.items()):
        src_path = source_dir / filename
        out_names = [f"{slug}-{size}.webp" for size in sizes]
        expected_names.update(out_names)

        fingerprint = compute_input_fingerprint(
            source_files={filename: src_path},
            generator_files=generator_files,
            config={**cfg, "slug": slug, "sourceFilename": filename},
            dependencies=deps,
        )

        if not force and entry_outputs_current(
            entries.get(slug),
            expected_fingerprint=fingerprint,
            expected_filenames=out_names,
            output_dir=output_dir,
        ):
            new_entries[slug] = entries[slug]
            continue

        if filename not in source_cache:
            with Image.open(src_path) as image:
                raw_img = ImageOps.exif_transpose(image).convert("RGBA")
            if raw_img.size != (1024, 1024):
                raise ValueError(f"{filename} must be 1024x1024, received {raw_img.width}x{raw_img.height}")
            source_cache[filename] = _remove_connected_white_canvas(raw_img)
        source = source_cache[filename]

        out_hashes: dict[str, str] = {}
        for size in sizes:
            rendered = source.resize((size, size), Image.Resampling.LANCZOS)
            out_name = f"{slug}-{size}.webp"
            out_path = output_dir / out_name
            if _write_if_changed(out_path, _webp_bytes(rendered)):
                changed.append(out_path)
            out_hashes[out_name] = sha256_file(out_path)

        new_entries[slug] = {
            "sourceFilename": filename,
            "inputFingerprint": fingerprint,
            "outputs": out_hashes,
        }

    # Remove obsolete/stale generated variants so an old thumbnail can never survive
    for stale in output_dir.glob("*.webp"):
        if stale.name not in expected_names:
            stale.unlink()
            changed.append(stale)

    save_manifest(manifest_path, {"schemaVersion": 1, "dependencies": deps, "entries": new_entries})
    return changed


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--force", action="store_true", help="Force full regeneration ignoring content-hash cache.")
    args = parser.parse_args()
    changed = build_assets(force=args.force)
    status = (
        f"generated {len(changed)} changed file(s)"
        if changed
        else "reused all committed assets (content-hash verified)"
    )
    print(f"Approved visual cue assets: {status} in {OUTPUT_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
