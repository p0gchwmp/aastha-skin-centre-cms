"""Public editorial assets only; no clinic/database writes or patient images."""
import hashlib
import json
from io import BytesIO
from pathlib import Path
from urllib.request import Request, urlopen
from PIL import Image, ImageOps, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'audit-artifacts/flagship-enrichment-review'
ASSETS = (
    ('skin-hand',7479530,'Angela Roma','https://www.pexels.com/photo/close-up-photo-of-a-person-s-hand-7479530/','Natural skin detail; medical scope, not diagnosis'),
    ('hair-ritual',28994390,'Beyzanur K.','https://www.pexels.com/photo/applying-hair-serum-with-precision-dropper-28994390/','Illustrative hair-care detail; not a clinic procedure or prescription'),
    ('care-still',7795756,'Alesia Kozik','https://www.pexels.com/photo/brown-bottle-on-towels-7795756/','Personal-care still life; not clinic equipment'),
    ('cotton-detail',6690193,'Tara Winstead','https://www.pexels.com/photo/relaxation-texture-abstract-white-6690193/','Cotton material detail; journal and care'),
    ('sun-care',7863070,'Kindel Media','https://www.pexels.com/photo/photo-of-sunscreen-on-a-person-s-hand-7863070/','Illustrative outdoor personal care; not a treatment recommendation'),
    ('daily-care',8989967,'Alena Darmel','https://www.pexels.com/photo/a-person-pouring-toner-on-a-cotton-8989967/','Personal skincare routine; not a patient or treatment result'),
)

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    target=ROOT/'home/static/images/flagship'
    records=[]
    sheet=Image.new('RGB',(1200,1160),'#f6f0e8')
    draw=ImageDraw.Draw(sheet)
    for index,(name,pid,author,page,role) in enumerate(ASSETS):
        url=f'https://images.pexels.com/photos/{pid}/pexels-photo-{pid}.jpeg?auto=compress&cs=tinysrgb&w=1600'
        request=Request(url,headers={'User-Agent':'Aastha-local-design-review/1.0'})
        payload=urlopen(request,timeout=40).read()
        original=ImageOps.exif_transpose(Image.open(BytesIO(payload))).convert('RGB')
        thumb=ImageOps.fit(original,(380,450))
        x=(index%3)*400;y=(index//3)*580
        sheet.paste(thumb,(x,y));draw.text((x+8,y+462),name,fill='#762844');draw.text((x+8,y+485),author,fill='#30262a');draw.text((x+8,y+510),'Illustrative / approval pending',fill='#30262a')
        variants=[]
        for width in (480,960,1280):
            path=target/f'{name}-{width}.webp'
            image=original.copy();image.thumbnail((width,round(width*original.height/original.width)))
            image.save(path,'WEBP',quality=79,method=6)
            variants.append({'file':path.name,'width':image.width,'height':image.height,'bytes':path.stat().st_size,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
            path.with_suffix('.webp.json').write_text(json.dumps({'source':page,'author':author,'licence':'https://www.pexels.com/license/','role':role,'approval':'Local illustrative placement only; production approval pending'},indent=2),encoding='utf8')
        records.append({'name':name,'source':page,'download':url,'author':author,'role':role,'licence':'https://www.pexels.com/license/','sourceSha256':hashlib.sha256(payload).hexdigest(),'approval':'Local illustration; not Aastha patients, premises, equipment or results','variants':variants})
    sheet.save(OUT/'asset-contact-sheet.jpg',quality=92)
    (OUT/'asset-manifest.json').write_text(json.dumps(records,indent=2),encoding='utf8')
    print('Prepared',len(records),'distinct editorial sources and responsive renditions')

if __name__=='__main__':main()
