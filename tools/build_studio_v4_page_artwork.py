"""Encode private originals without altering their imagery; original hashes remain reviewable."""
from pathlib import Path
import hashlib
import json
import sys
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from home.studio_v4_page_artwork import STUDIES, WIDTHS, AVIF_STUDIES


def main():
    art = ROOT / 'audit-artifacts/page-artwork-studies/artwork'
    (art / 'renditions').mkdir(parents=True, exist_ok=True)
    manifest = []
    for key, data in STUDIES.items():
        original = art / 'originals' / data['original']
        with Image.open(original) as image:
            image = image.convert('RGB')
            assert image.size == (1448, 1086), (key, image.size)
            row = {'key': key, 'original': data['original'], 'width': image.width, 'height': image.height,
                   'original_sha256': hashlib.sha256(original.read_bytes()).hexdigest(), 'renditions': []}
            for width in WIDTHS:
                file = art / 'renditions' / f'{key}-{width}.webp'
                resized = image.resize((width, round(width * image.height / image.width)), Image.Resampling.LANCZOS)
                resized.save(file, 'WEBP', quality=74 if key in AVIF_STUDIES and width<=800 else 80, method=6)
                row['renditions'].append({'file': file.name, 'width': width, 'bytes': file.stat().st_size, 'sha256': hashlib.sha256(file.read_bytes()).hexdigest()})
                if key in AVIF_STUDIES:
                    file = art / 'renditions' / f'{key}-{width}.avif'
                    resized.save(file, 'AVIF', quality=45 if width<=800 else 60, speed=6)
                    row['renditions'].append({'file': file.name, 'width': width, 'bytes': file.stat().st_size, 'sha256': hashlib.sha256(file.read_bytes()).hexdigest()})
            manifest.append(row)
    (art / 'renditions.json').write_text(json.dumps(manifest, indent=2), encoding='utf-8')
    print('Four original PNGs preserved; 32 WebP renditions and 16 AVIF print renditions. Cropping is nondestructive CSS framing.')


if __name__ == '__main__':
    main()
