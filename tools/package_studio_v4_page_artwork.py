"""Data-free private artwork review: exact source, original media, actual pages and films."""
from pathlib import Path
import csv,gzip,hashlib,html,io,json,shutil,subprocess,zipfile,sys

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/(sys.argv[1] if len(sys.argv)>1 else 'audit-artifacts/page-artwork-final-review')
ART=ROOT/'audit-artifacts/page-artwork-studies/artwork'
BASE='f3fe598cb4345fab5fd81c51f4fd9c31f971d4b1'
FILMS={'desktop-artwork':'Mouse · all four artwork inspections and real reading links','mobile-artwork':'Touch · full images, native detail panning and reading','keyboard-artwork':'Keyboard · open, native arrow-key panning, Escape and reading','reduced-motion-artwork':'Reduced motion · static inspection without the artwork motion engine','no-javascript-artwork':'No JavaScript · complete artwork and published articles','laser-scroll-pause':'Whole-image scroll framing, global Pause and teardown','page-scale-200-percent':'Chromium 200% page-scale emulation and real guide navigation'}
PAGES={'eczema':'A · Eczema chapter / relief landscape','laser':'B · Laser hair reduction / sculptural still life','oily':'C · Oily Skin and Acne / intaglio study','marks':'D · Post-Acne Dark Marks / complementary contact print'}


def git(*args):return subprocess.check_output(['git','-C',str(ROOT),*args])


def main():
    sha=git('rev-parse','HEAD').decode().strip()
    assert sha!=BASE and not git('diff','HEAD','--name-only').strip()
    verification=json.loads((OUT/'verification.json').read_text(encoding='utf-8'));assert verification['sourceSha']==sha
    (OUT/'source.patch').write_bytes(git('diff','--binary',BASE,'HEAD'))
    (OUT/'changed-files.txt').write_bytes(git('diff','--stat',BASE,'HEAD'))
    shutil.copytree(ROOT/'docs/page-artwork-studies',OUT/'documents',dirs_exist_ok=True)
    (OUT/'RUN_LOCAL.ps1').write_text("& (Join-Path $PSScriptRoot '../../tools/run_studio_v4_page_artwork_review.ps1')\n",encoding='utf-8')
    recordings={}
    for name in FILMS:
        source=OUT/f'{name}.webm';assert source.stat().st_size>10000,name
        target=OUT/f'{name}.mp4'
        subprocess.run(['ffmpeg','-y','-i',str(source),'-c:v','libx264','-preset','fast','-crf','21','-pix_fmt','yuv420p','-movflags','+faststart',str(target)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration,size:stream=codec_name,nb_frames,width,height','-of','json',str(target)]))
        assert float(probe['format']['duration'])>3 and int(probe['streams'][0]['nb_frames'])>60,name
        subprocess.run(['ffmpeg','-v','error','-i',str(target),'-f','null','-'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        recordings[name]=probe
    (OUT/'recording-verification.json').write_text(json.dumps(recordings,indent=2),encoding='utf-8')
    performance=verification['performance']
    with(OUT/'performance.csv').open('w',encoding='utf-8-sig',newline='')as f:
        writer=csv.writer(f);writer.writerow(['Scenario','Performance','LCP ms','CLS','Bytes'])
        writer.writerows([r['scenario'],r['performance'],r['lcp_ms'],round(r['cls'],5),r['bytes']]for r in performance)
    style='*{box-sizing:border-box}body{margin:0;background:#f7f6f0;color:#183d36;font:16px/1.6 system-ui}main{max-width:1500px;margin:auto;padding:35px}h1{font-size:clamp(2rem,5vw,4.5rem);line-height:1.05;max-width:21ch}h2{font-size:1.7rem}a{color:inherit}section{padding:30px 0;border-top:1px solid #a8b6ac}.pair{display:grid;grid-template-columns:1fr 1fr;gap:22px}.originals{display:grid;grid-template-columns:1fr 1fr;gap:25px}figure{margin:0}img,video{display:block;width:100%;height:auto;background:#deded3}video{max-height:650px}figcaption{padding:12px 0}.held{border-left:5px solid #843822;padding:18px;background:#f1e1cc}select{font:inherit;padding:10px}table{border-collapse:collapse;width:100%;font-size:.85rem}td,th{text-align:left;border-bottom:1px solid #bbc7bd;padding:9px}details{margin-block:15px}summary{cursor:pointer;min-height:44px}@media(max-width:700px){main{padding:22px}.pair,.originals{grid-template-columns:1fr}table{display:block;overflow:auto}}'
    page=f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Aastha · four private page artwork studies</title><style>{style}</style><main><p>PRIVATE DEVELOPMENT · {sha}</p><h1>Four chapters. Four visual premises.</h1><p>Original artwork inside current Wagtail treatment and journal pages. Accepted Atlas, Folio, homepage and directories remain preserved. P02 retains its typographic cover.</p><p><a href="documents/IMPLEMENTATION.md">Source decisions</a> · <a href="source.patch">Exact Git patch</a> · <a href="documents/INDEPENDENT_REVIEW.md">Independent art critique</a> · <a href="documents/RIGHTS_AND_CLINICAL_LEDGER.md">Rights, context and five anatomy questions</a> · <a href="verification.json">Verification</a> · <a href="browser-report.json">Actual browser evidence</a></p><p class="held">All four artworks are private candidates, not cleared production media. D has a specific blood-cell/inflamed-tissue association risk that requires explicit judgment. No new Closed Comedone diagram was generated. Native browser-toolbar zoom was not verified; page-scale, reflow and enlarged-text checks are identified separately.</p><section><h2>The four unchanged originals</h2><div class="originals">'
    provenance=json.loads((ART/'provenance.json').read_text(encoding='utf-8'))
    for asset in provenance['assets']:
        page+=f'<figure><a href="../page-artwork-studies/artwork/originals/{asset["file"]}"><img src="../page-artwork-studies/artwork/originals/{asset["file"]}" alt="{html.escape(asset["title"])}"></a><figcaption>{html.escape(asset["title"])} · <a href="../page-artwork-studies/artwork/provenance.json">Exact prompt and generation record</a> · <a href="../page-artwork-studies/artwork/renditions.json">Original/rendition hashes</a></figcaption></figure>'
    page+='</div></section><section><h2>Actual interactions</h2><div class="pair">'
    for key,label in FILMS.items():page+=f'<figure><video controls preload="metadata" src="{key}.mp4"></video><figcaption>{html.escape(label)}</figcaption></figure>'
    page+='</div><p>Each film passed duration/frame-count and complete H.264 decode checks. Touch is browser-emulated; physical-phone kinetic-scroll timing is not certified. The artwork viewer contains no clinical information required to read the guide.</p></section><label>Viewport <select id="width"><option>1440</option><option>768</option><option>390</option><option>320</option></select></label>'
    for key,label in PAGES.items():
        page+=f'<section><h2>{label}</h2><div class="pair"><figure><img data-prefix="before/{key}-" src="before/{key}-1440.png" alt="Before {html.escape(label)}"><figcaption>Before · accepted f3fe598 opening</figcaption></figure><figure><img data-prefix="after/{key}-" src="after/{key}-1440.png" alt="After {html.escape(label)}"><figcaption>After · actual private Wagtail page</figcaption></figure></div>'
        if key=='marks':page+='<p>The initial P02 opening above is preserved. The complementary artwork follows it:</p><img data-prefix="after/marks-art-" src="after/marks-art-1440.png" alt="Complete held pigment print in its actual post-acne page">'
        page+=f'<details><summary>Complete opening composition</summary><img data-prefix="after/{key}-cover-" src="after/{key}-cover-1440.png" alt="Complete {html.escape(label)} opening"></details></section>'
    page+='<section><h2>Patient Concerns · dock clearance</h2><div class="pair"><figure><img data-prefix="before/concerns-" src="before/concerns-1440.png" alt="Before concern opening"><figcaption>Before</figcaption></figure><figure><img id="concern-after" src="after/concerns-320x900-text1.png" alt="After dock clearance at320"><figcaption>320×900 · clinical font sizes unchanged; shorter viewport/text checks in browser report</figcaption></figure></div></section><section><h2>Measured performance</h2><table><tr><th>Scenario</th><th>Performance</th><th>LCP ms</th><th>CLS</th><th>Bytes</th></tr>'
    for r in performance:page+='<tr>'+''.join(f'<td>{v}</td>'for v in[r['scenario'],r['performance'],r['lcp_ms'],round(r['cls'],5),r['bytes']])+'</tr>'
    page+='</table><p>Cold local production-like Lighthouse navigations, isolated from regression workloads. Private previews remain noindex. These are measurements, not production release approval.</p></section><section><h2>Review boundary</h2><p>Only four new conceptual studies. No new anatomical illustration, borrowed reference input, fabricated patient, real equipment or result. Owner creative selection, commercial-rights and applicable clinical-context approval remain pending. All prior P01/P03/P02, Derma Dew, clinical media and nineteen local-area holds remain. No push, merge, Render, staging, deployment or production CMS change.</p><p>To rebuild an isolated sample preview, use RUN_LOCAL.ps1 inside this evidence folder. It creates a fresh local database; no database is included.</p></section></main><script>document.querySelector("#width").addEventListener("change",e=>document.querySelectorAll("[data-prefix]").forEach(i=>i.src=i.dataset.prefix+e.target.value+".png"))</script></html>'
    (OUT/'review.html').write_text(page,encoding='utf-8')
    archive=zipfile.ZipFile(io.BytesIO(git('archive','--format=zip','HEAD')))
    package=OUT.parent/f'Aastha-Page-Artwork-{sha[:7]}-private-review.zip'
    payload={};excluded=[]
    def safe(name):
        p=Path(name)
        return not('/clinical-results/'in name or name.startswith('media/')or p.suffix.lower()in{'.sqlite3','.db','.sql','.dump','.pem','.key'}or(p.name.startswith('.env')and p.name!='.env.example'))
    with zipfile.ZipFile(package,'w',zipfile.ZIP_DEFLATED,compresslevel=6)as target:
        for item in archive.infolist():
            n=item.filename
            if item.is_dir():continue
            if not safe(n):excluded.append(n);continue
            data=archive.read(item);target.writestr('source/'+n,data);payload[n]=hashlib.sha256(data).hexdigest()
        for folder in[OUT,ART,ROOT/'audit-artifacts/premium-visual-pilots/artwork',ROOT/'audit-artifacts/completion-batch-5/artwork',ROOT/'home/static/ui']:
            for file in folder.rglob('*'):
                relative=file.relative_to(ROOT).as_posix()
                if not file.is_file()or not safe(relative)or any(p in file.relative_to(folder).parts for p in ('raw-video','media','staticfiles'))or file.suffix=='.webm'or file.name.startswith(('diagnostic-','critic-'))or'-draft'in file.name:continue
                if relative in payload:continue
                target.write(file,'source/'+relative);payload[relative]=hashlib.sha256(file.read_bytes()).hexdigest()
        for file in(ROOT/'home/static/css').glob('*-bundle.css'):
            relative=file.relative_to(ROOT).as_posix();target.write(file,'source/'+relative);payload[relative]=hashlib.sha256(file.read_bytes()).hexdigest()
        target.writestr('README.txt',f'PRIVATE AASTHA PAGE ARTWORK REVIEW / {sha}\nOpen source/audit-artifacts/page-artwork-final-review/review.html.\nFour originals, exact prompts/hashes, actual responsive Wagtail pages, playable films, source patch and verification. All new media remain held. The full P02 typographic cover and accepted V4 scenes are preserved.\nRUN_LOCAL.ps1 creates an isolated sample fixture. No database, secrets or patient-result binaries are included. No deployment.\n')
        target.writestr('payload-manifest.json',json.dumps({'sourceSha':sha,'files':payload},indent=2))
        target.writestr('excluded-clinical-media-and-data.txt','\n'.join(excluded))
    with zipfile.ZipFile(package)as z:assert z.testzip()is None
    Path(str(package)+'.sha256').write_text(hashlib.sha256(package.read_bytes()).hexdigest()+'  '+package.name+'\n',encoding='utf-8')
    print(package)


if __name__=='__main__':main()
