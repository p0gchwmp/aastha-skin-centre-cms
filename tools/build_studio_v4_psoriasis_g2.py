"""One fresh G2 master and existing rendition parameters; byte-copy G1, never rebuild it."""
from pathlib import Path
import hashlib,json,shutil
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'audit-artifacts/psoriasis-g1-g2-comparison-2026-11-17'
DOC=ROOT/'docs/psoriasis-g1-g2-comparison'
SOURCE=Path('C:/Users/GIGABYTE/.codex/generated_images/01a1c57a-b934-7823-930f-7de7221db6b9/exec-65d7af97-73de-49dc-859b-1f3dd24851b3.png')


def main():
    art=OUT/'artwork';(art/'originals').mkdir(parents=True,exist_ok=False);(art/'renditions').mkdir()
    original=art/'originals/G2-the-space-between.png';shutil.copyfile(SOURCE,original)
    digest=hashlib.sha256(original.read_bytes()).hexdigest();assert original.read_bytes()==SOURCE.read_bytes();rows=[]
    with Image.open(original) as image:
        assert image.size==(1536,1024) and image.format=='PNG'
        for width in (320,480,640,700,800,960,1280,1536):
            resized=image.convert('RGB').resize((width,round(width*2/3)),Image.Resampling.LANCZOS)
            for kind,options in [('webp',{'quality':80,'method':6}),('avif',{'quality':58,'speed':6})]:
                file=art/'renditions'/f'psoriasis-{width}.{kind}';resized.save(file,kind.upper(),**options)
                rows.append({'file':file.name,'width':width,'height':resized.height,'bytes':file.stat().st_size,'sha256':hashlib.sha256(file.read_bytes()).hexdigest()})
    record={'candidate':'G2','original':original.name,'sha256':digest,'width':1536,'height':1024,'renditions':rows}
    (DOC/'ASSET_HASHES.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
    provenance={'candidate':'G2 — The Space Between','date':'2026-11-17','provider':'OpenAI','tool':'image_gen.imagegen','backendModel':'Not exposed by the built-in tool','mode':'original text-to-image','generationCalls':1,'refinementCalls':0,'sourceImageInputs':[],'G1PassedAsInput':False,'thirdPartyReferencesPassed':False,'promptFile':'GENERATION_PROMPT.txt','prompt':(DOC/'GENERATION_PROMPT.txt').read_text(encoding='utf-8').rstrip('\n'),'transparent_background':False,'providerOutputPath':str(SOURCE),'preservedMaster':str(original.relative_to(ROOT)),'format':'PNG','width':1536,'height':1024,'sha256':digest,'masterRetouching':False,'rights':'PENDING; provenance is not commercial-rights clearance'}
    (DOC/'GENERATION_RECORD.json').write_text(json.dumps(provenance,indent=2,ensure_ascii=False),encoding='utf-8')
    g1=ROOT/'audit-artifacts/psoriasis-artwork-pilot-2026-11-17/artwork';assert not(art/'G1').exists();shutil.copytree(g1,art/'G1')
    print(json.dumps(record,indent=2))


if __name__=='__main__':main()
