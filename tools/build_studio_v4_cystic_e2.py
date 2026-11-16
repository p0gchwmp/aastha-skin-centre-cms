"""Encode one E2 master with the accepted encoder parameters; do not touch E1."""
from pathlib import Path
import hashlib,json,shutil
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
ART=ROOT/'audit-artifacts/cystic-final-comparison-2026-11-17/artwork'
WIDTHS=(320,480,640,700,800,960,1280,1448)


def main():
    original=ART/'originals/E2-the-narrow-bearing.png'
    digest=hashlib.sha256(original.read_bytes()).hexdigest()
    assert digest=='c4b8e48a25ebf60aa65f9b9b55670b420e725f32f22f9cd3af14e1c218bac16a'
    (ART/'renditions').mkdir(exist_ok=False)
    with Image.open(original)as image:
        assert image.size==(1448,1086)
        rows=[]
        for width in WIDTHS:
            resized=image.convert('RGB').resize((width,width*3//4),Image.Resampling.LANCZOS)
            for kind,options in [('webp',{'quality':80,'method':6}),('avif',{'quality':58,'speed':6})]:
                file=ART/'renditions'/f'cystic-{width}.{kind}';resized.save(file,kind.upper(),**options)
                rows.append({'file':file.name,'width':width,'height':resized.height,'bytes':file.stat().st_size,'sha256':hashlib.sha256(file.read_bytes()).hexdigest()})
    record={'candidate':'E2','original':original.name,'width':1448,'height':1086,'sha256':digest,'renditions':rows}
    (ROOT/'docs/cystic-final-comparison/E2_HASHES.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
    # Byte-for-byte E1 reference copy for the compact portable comparison. Originals stay in place.
    source=ROOT/'audit-artifacts/cystic-acne-pilot-2026-11-17/artwork'
    assert not(ART/'E1').exists()
    shutil.copytree(source,ART/'E1')
    for row in rows:print(row['file'],row['bytes'])


if __name__=='__main__':main()
