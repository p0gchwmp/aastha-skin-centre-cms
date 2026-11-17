"""Encode only the single F2 edit; byte-copy F1 for comparison without rebuilding it."""
from pathlib import Path
import hashlib,json,shutil
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];ART=ROOT/'audit-artifacts/eruptions-f1-f2-refinement-2026-11-17/artwork'
WIDTHS=(320,480,640,700,800,960,1280,1536)


def main():
    original=ART/'originals/F2-refined-composition.png';digest=hashlib.sha256(original.read_bytes()).hexdigest()
    assert digest=='818e67f98e79a945781a6fbdb4af9149a5c0b0692ce41872e82d551b9b9bab9e'
    (ART/'renditions').mkdir(exist_ok=False);rows=[]
    with Image.open(original)as image:
        assert image.size==(1536,1024)
        for width in WIDTHS:
            resized=image.convert('RGB').resize((width,round(width*2/3)),Image.Resampling.LANCZOS)
            for kind,options in [('webp',{'quality':80,'method':6}),('avif',{'quality':58,'speed':6})]:
                file=ART/'renditions'/f'eruptions-{width}.{kind}';resized.save(file,kind.upper(),**options)
                rows.append({'file':file.name,'width':width,'height':resized.height,'bytes':file.stat().st_size,'sha256':hashlib.sha256(file.read_bytes()).hexdigest()})
    record={'candidate':'F2','original':original.name,'sha256':digest,'width':1536,'height':1024,'renditions':rows}
    (ROOT/'docs/eruptions-f1-f2-refinement/F2_HASHES.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
    source=ROOT/'audit-artifacts/acne-like-eruptions-pilot-2026-11-17/artwork';assert not(ART/'F1').exists();shutil.copytree(source,ART/'F1')
    for row in rows:print(row['file'],row['bytes'])


if __name__=='__main__':main()
