"""Encode only the new immutable master; never rebuild the four accepted artworks."""
from pathlib import Path
import hashlib, json
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / 'audit-artifacts/cystic-acne-pilot-2026-11-17/artwork'
WIDTHS = (320, 480, 640, 700, 800, 960, 1280, 1448)


def main():
    original = ART / 'originals/E-weight-and-space.png'
    digest = hashlib.sha256(original.read_bytes()).hexdigest()
    assert digest == '2b70799cf173558e05c389843712e5c1b2944964854f787f8375069a7bf35e65'
    destination = ART / 'renditions'
    destination.mkdir(exist_ok=False)
    rows = []
    with Image.open(original) as source:
        assert source.size == (1448, 1086)
        image = source.convert('RGB')
        for width in WIDTHS:
            resized = image.resize((width, round(width * 3 / 4)), Image.Resampling.LANCZOS)
            for kind, options in [('webp', {'quality': 80, 'method': 6}), ('avif', {'quality': 58, 'speed': 6})]:
                file = destination / f'cystic-{width}.{kind}'
                resized.save(file, kind.upper(), **options)
                rows.append({'file': file.name, 'width': width, 'height': resized.height, 'bytes': file.stat().st_size,
                             'sha256': hashlib.sha256(file.read_bytes()).hexdigest()})
    assert hashlib.sha256(original.read_bytes()).hexdigest() == digest
    manifest = {'original': original.name, 'sha256': digest, 'width': 1448, 'height': 1086, 'renditions': rows}
    (ART / 'renditions.json').write_text(json.dumps(manifest, indent=2), encoding='utf-8')
    (ROOT / 'docs/cystic-acne-pilot/ASSET_HASHES.json').write_text(json.dumps(manifest, indent=2), encoding='utf-8')
    print(json.dumps(manifest, indent=2))


if __name__ == '__main__':
    main()
