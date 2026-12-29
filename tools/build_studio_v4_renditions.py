"""Build screen crops from the existing licensed Studio and Flagship artwork."""

from pathlib import Path
import argparse
import sys

from PIL import Image, ImageOps


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from home.studio_v4_photo_specs import SCREEN_RENDITIONS, STUDIO_PHOTOS
from tools._asset_hash_cache import (
    compute_input_fingerprint,
    entry_outputs_current,
    load_manifest,
    pillow_dependency_signature,
    save_manifest,
    sha256_file,
)

IMAGES = ROOT / "home/static/images"
MANIFEST_PATH = ROOT / "home/static_src/studio-v4-renditions.manifest.json"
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


def build_renditions(
    *,
    release: bool = False,
    force: bool = False,
    images_root: Path = IMAGES,
    output_dir: Path | None = None,
    manifest_path: Path = MANIFEST_PATH,
    dependencies: dict[str, str] | None = None,
) -> list[Path]:
    output = output_dir if output_dir is not None else (images_root / "studio-v4-renditions")
    output.mkdir(parents=True, exist_ok=True)
    if release and output_dir is None:
        build_release_styles()

    deps = dependencies if dependencies is not None else pillow_dependency_signature()
    manifest = load_manifest(manifest_path)
    entries: dict[str, dict] = dict(manifest.get("entries", {}))
    mode_key = "release" if release else "preview"
    frames = SCREEN_RENDITIONS if release else CROPS
    generator_files = [
        Path(__file__).resolve(),
        Path(__file__).resolve().parent / "_asset_hash_cache.py",
        ROOT / "home/studio_v4_photo_specs.py",
    ]

    expected_mode_files: set[str] = set()
    changed: list[Path] = []
    new_mode_keys: set[str] = set()

    for frame, (aspect, widths, photos) in frames.items():
        for photo in photos:
            folder = "studio" if photo in STUDIO_PHOTOS else "flagship"
            src_path = images_root / folder / f"{photo}-1280.webp"
            entry_key = f"{mode_key}:{frame}:{photo}"
            new_mode_keys.add(entry_key)
            out_names = [f"{photo}-{frame}-{width}.webp" for width in widths]
            expected_mode_files.update(out_names)

            fingerprint = compute_input_fingerprint(
                source_files={f"{folder}/{photo}-1280.webp": src_path},
                generator_files=generator_files,
                config={"mode": mode_key, "frame": frame, "aspect": aspect, "widths": list(widths), "quality": 79, "method": 6},
                dependencies=deps,
            )

            if not force and entry_outputs_current(
                entries.get(entry_key),
                expected_fingerprint=fingerprint,
                expected_filenames=out_names,
                output_dir=output,
            ):
                continue

            out_hashes: dict[str, str] = {}
            with Image.open(src_path) as image:
                for width in widths:
                    ratio = aspect or image.width / image.height
                    crop = ImageOps.fit(image, (width, round(width / ratio)), Image.Resampling.LANCZOS)
                    out_name = f"{photo}-{frame}-{width}.webp"
                    out_path = output / out_name
                    crop.save(out_path, quality=79, method=6)
                    changed.append(out_path)
                    out_hashes[out_name] = sha256_file(out_path)

            entries[entry_key] = {
                "source": f"{folder}/{photo}-1280.webp",
                "inputFingerprint": fingerprint,
                "outputs": out_hashes,
            }

    # Prune stale entries/files belonging to this mode (release = *-screen-*.webp; preview = non-screen)
    for k in list(entries.keys()):
        if k.startswith(f"{mode_key}:") and k not in new_mode_keys:
            entries.pop(k, None)
    for stale in output.glob("*.webp"):
        is_screen = "-screen-" in stale.name
        if (release and is_screen and stale.name not in expected_mode_files) or (
            not release and not is_screen and stale.name not in expected_mode_files
        ):
            stale.unlink()
            changed.append(stale)

    save_manifest(manifest_path, {"schemaVersion": 1, "dependencies": deps, "entries": entries})
    return changed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--release", action="store_true", help="Build the public renderer's screen renditions.")
    parser.add_argument("--force", action="store_true", help="Force full regeneration ignoring content-hash cache.")
    args = parser.parse_args()
    changed = build_renditions(release=args.release, force=args.force)
    mode = "release" if args.release else "preview"
    status = f"generated {len(changed)} changed file(s)" if changed else "reused all committed renditions (content-hash verified)"
    print(f"Studio V4 {mode} renditions: {status}")


if __name__ == "__main__":
    main()
