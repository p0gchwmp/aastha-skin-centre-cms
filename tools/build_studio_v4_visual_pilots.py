"""Export original pilot artwork without semantic editing or upscaling."""
from pathlib import Path
import hashlib,json
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
ART=ROOT/'audit-artifacts/premium-visual-pilots/artwork'
FILES={'exhibition':'A-loom-of-light.png','discovery':'B-field-of-possibilities.png','whiteheads':'C-closed-comedone.png'}
def main():
 (ART/'renditions').mkdir(exist_ok=True)
 rows=[]
 for key,name in FILES.items():
  source=ART/'originals'/name;im=Image.open(source).convert('RGB');widths=[w for w in ((320,480,640,700,800,960) if key=='discovery' else (320,480,640,960,1280,1600,1920)) if w<=im.width]
  outputs=[]
  for width in widths:
   file=ART/'renditions'/f'{key}-{width}.webp';im.resize((width,round(width*im.height/im.width)),Image.Resampling.LANCZOS).save(file,quality=75 if key=='discovery' and width<=800 else 81,method=6)
   outputs.append({'width':width,'format':'webp','bytes':file.stat().st_size,'sha256':hashlib.sha256(file.read_bytes()).hexdigest()})
   if key=='discovery':
    file=ART/'renditions'/f'{key}-{width}.avif';im.resize((width,round(width*im.height/im.width)),Image.Resampling.LANCZOS).save(file,quality=45 if width<=800 else 60,speed=6)
    outputs.append({'width':width,'format':'avif','bytes':file.stat().st_size,'sha256':hashlib.sha256(file.read_bytes()).hexdigest()})
  rows.append({'key':key,'source':name,'width':im.width,'height':im.height,'sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'renditions':outputs})
 (ART/'renditions.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
 print([(r['key'],[(x['width'],x['bytes'])for x in r['renditions']])for r in rows])
if __name__=='__main__':main()
