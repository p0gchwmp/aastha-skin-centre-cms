"""Deterministic SHA-256 content-hash incremental build helpers for static asset generators.

Eliminates reliance on filesystem modification timestamps (`mtime`), which are unreliable
across `git clone`, `git archive`, and containerized cloud builds (Render/GitHub Actions).

Regeneration is triggered whenever ANY of the following change:
- Source image or stylesheet bytes (SHA-256).
- Generator or specification Python source bytes (SHA-256).
- Dependency runtime versions (e.g. Pillow and libwebp versions).
- Encoding/resize configuration (sizes, quality, method, aspect ratios).
- Missing or byte-altered output files (verified via per-output SHA-256).
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import PIL
from PIL import features as pil_features


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_text_normalized(path: Path) -> str:
    """Line-ending-normalized SHA-256 for text/Python generator files so Windows CRLF
    and Linux/git-archive LF produce identical deterministic cache fingerprints."""
    raw = path.read_bytes().replace(b"\r\n", b"\n")
    return hashlib.sha256(raw).hexdigest()


def pillow_dependency_signature() -> dict[str, str]:
    webp_ver = ""
    try:
        webp_ver = str(pil_features.version("webp") or "")
    except Exception:
        webp_ver = ""
    return {
        "pillow": str(getattr(PIL, "__version__", "")),
        "webp": webp_ver,
    }


def compute_input_fingerprint(
    *,
    source_files: dict[str, Path],
    generator_files: list[Path],
    config: dict[str, Any],
    dependencies: dict[str, str] | None = None,
) -> str:
    payload = {
        "sources": {key: sha256_file(path) for key, path in sorted(source_files.items())},
        "generators": {path.name: sha256_text_normalized(path) for path in sorted(generator_files, key=lambda p: p.name)},
        "dependencies": dependencies if dependencies is not None else pillow_dependency_signature(),
        "config": config,
    }
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def load_manifest(path: Path) -> dict[str, Any]:
    if not path.is_file():
        return {"schemaVersion": 1, "entries": {}}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(data, dict) and isinstance(data.get("entries"), dict):
            return data
    except Exception:
        pass
    return {"schemaVersion": 1, "entries": {}}


def save_manifest(path: Path, data: dict[str, Any]) -> bool:
    path.parent.mkdir(parents=True, exist_ok=True)
    rendered = json.dumps(data, indent=2, sort_keys=True) + "\n"
    if path.is_file() and path.read_text(encoding="utf-8") == rendered:
        return False
    path.write_text(rendered, encoding="utf-8")
    return True


def entry_outputs_current(
    entry: dict[str, Any] | None,
    *,
    expected_fingerprint: str,
    expected_filenames: list[str],
    output_dir: Path,
) -> bool:
    """Returns True ONLY if input fingerprint AND every expected output file SHA-256 match."""
    if not isinstance(entry, dict):
        return False
    if entry.get("inputFingerprint") != expected_fingerprint:
        return False
    recorded_outputs = entry.get("outputs")
    if not isinstance(recorded_outputs, dict):
        return False
    if set(recorded_outputs.keys()) != set(expected_filenames):
        return False
    for name in expected_filenames:
        out_path = output_dir / name
        if not out_path.is_file():
            return False
        if sha256_file(out_path) != recorded_outputs[name]:
            return False
    return True
