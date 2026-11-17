"""Compact F1/F2 review, with original provenance and no automatic selection."""
from pathlib import Path
import hashlib,html,json,shutil,subprocess,zipfile
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'audit-artifacts/eruptions-f1-f2-refinement-2026-11-17';DOC=ROOT/'docs/eruptions-f1-f2-refinement'
BASE='f590e41f0c921ef3a5ab76ea3dfb66fcc2c91115'
def git(*args):return subprocess.check_output(['git','-C',str(ROOT),*args])
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def nodes(item):
    if isinstance(item,dict):
        if item.get('type')=='node':yield item
        for value in item.values():yield from nodes(value)
    elif isinstance(item,list):
        for value in item:yield from nodes(value)


def main():
    sha=git('rev-parse','HEAD').decode().strip();assert sha!=BASE and not git('diff','HEAD','--name-only').strip()
    browser=read(OUT/'final-browser/browser-report.json');source=read(OUT/'source-review.json');run=read(OUT/'performance/run.json')
    assert browser['sourceSha']==source['sourceSha']==run['sourceSha']==sha
    assert len(browser['layouts'])==4 and not browser['errors']and not browser['failedNetwork']
    assert 'Ran 3 tests'in(OUT/'unit-final.log').read_text(encoding='utf-8')
    performance=[]
    for file in sorted((OUT/'performance').glob('*.json')):
        data=read(file)
        if 'lighthouseVersion'not in data:continue
        assert not data.get('runtimeError'),(file,data.get('runtimeError'))
        a=data['audits'];requests=a['network-requests']['details']['items'];images=[r for r in requests if r.get('resourceType')=='Image']
        row={'scenario':file.stem,'performance':round(data['categories']['performance']['score']*100),'accessibility':round(data['categories']['accessibility']['score']*100),'lcp_ms':a['largest-contentful-paint']['numericValue'],'cls':a['cumulative-layout-shift']['numericValue'],'lcp_element':list(nodes(a.get('largest-contentful-paint-element',{}))),'image_transfer_bytes':sum(r.get('transferSize',0)for r in images),'selected_artwork':[r['url']for r in images if '/__eruptions-artwork/'in r['url']],'failures':[r for r in requests if r.get('statusCode',200)>=400]}
        assert row['lcp_ms']<=2500 and row['cls']<.1 and not row['failures'],row
        performance.append(row)
    assert len(performance)==4
    recordings={}
    for name in ['desktop-inspection','mobile-inspection']:
        raw=OUT/'final-browser'/f'{name}.webm';target=OUT/f'{name}.mp4';assert raw.stat().st_size>10000
        subprocess.run(['ffmpeg','-y','-i',str(raw),'-c:v','libx264','-preset','fast','-crf','21','-pix_fmt','yuv420p','-movflags','+faststart',str(target)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration,size:stream=codec_name,nb_frames,width,height','-of','json',str(target)]))
        assert float(probe['format']['duration'])>5 and int(probe['streams'][0]['nb_frames'])>100
        subprocess.run(['ffmpeg','-v','error','-i',str(target),'-f','null','-'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);recordings[name]=probe
    verification={'sourceSha':sha,'baseline':BASE,'trackedClean':True,'editingCalls':1,'automaticSecondAttempts':0,'soleInput':'Unchanged original F1 PNG; SHA-256 bound in EDIT_RECORD.json','independentScores':{'F1':23,'F2':24,'threshold':24},'recommendation':'F2 for private owner selection, not automatically selected; F1 remains the default review profile','performance':performance,'recordings':recordings,'boundaryTests':3,'sourceEvidence':'source-review.json','browserEvidence':'final-browser/browser-report.json','medicalContext':'PENDING','commercialRights':'PENDING','publicPublication':'NOT AUTHORIZED','nativeZoom':'UNVERIFIED','physicalHandsets':'UNVERIFIED'}
    (OUT/'verification.json').write_text(json.dumps(verification,indent=2),encoding='utf-8');(OUT/'source.patch').write_bytes(git('diff','--binary',BASE,'HEAD'))
    shutil.copytree(DOC,OUT/'documents',dirs_exist_ok=True)
    for old,new in [('GENERATION_RECORD.json','F1_GENERATION_RECORD.json'),('ASSET_HASHES.json','F1_HASHES.json'),('INDEPENDENT_REVIEW.md','F1_PRIOR_REVIEW.md')]:shutil.copyfile(ROOT/'docs/acne-like-eruptions-pilot'/old,OUT/'documents'/new)
    style='*{box-sizing:border-box}body{margin:0;background:#f7f6f0;color:#183d36;font:16px/1.6 system-ui}main{overflow-wrap:anywhere;max-width:1450px;margin:auto;padding:30px}h1{font-size:clamp(2rem,5vw,4rem);line-height:1.05}section{border-top:1px solid #b5beb7;padding:30px 0}.pair{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:24px}img,video{display:block;width:100%;height:auto}video{max-height:650px}a{color:inherit}.held{padding:20px;background:#eee2d1}.small{display:flex;flex-wrap:wrap;gap:24px}.small>div{min-width:0;max-width:100%}.small img{width:320px;max-width:100%}.native{overflow:auto}.native img{width:1536px;max-width:none}summary{min-height:44px;cursor:pointer}select{font:inherit;padding:10px}table{width:100%;border-collapse:collapse;font-size:.85rem}td,th{border-bottom:1px solid #bcc5be;padding:10px;text-align:left}@media(max-width:700px){main{padding:20px}.pair{grid-template-columns:minmax(0,1fr)}table{display:block;overflow:auto}}'
    page=f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Aastha · F1 / F2 controlled refinement</title><style>{style}</style><main><p>PRIVATE OWNER SELECTION REVIEW · {sha}</p><h1>Same scene.<br>More breathing room.</h1><p>One controlled edit from the sole original F1 input. No second attempt. Independent scores: F1 23/30; F2 24/30 against the 24/30 gate. Recommendation: F2 for private owner selection. The website default remains F1.</p><p class="held">F2 is recognisably the same scene, not pixel- or geometry-identical. Grain, weave, folds and proportions were regenerated; the right margin remains tight. Approximately 8.4% headroom and the finished cloth edge improve framing, with roughly 10–15% scale reduction. Owner, clinical-context, commercial-rights and publication approvals remain pending.</p><p><a href="documents/INDEPENDENT_COMPARISON.md">Independent F1/F2 scores</a> · <a href="documents/EDIT_RECORD.json">Exact edit/source record</a> · <a href="documents/EDIT_PROMPT.txt">Edit prompt</a> · <a href="documents/F1_GENERATION_RECORD.json">Original F1 provenance</a> · <a href="documents/RIGHTS_AND_DECISIONS.md">Rights/decisions</a> · <a href="source.patch">Exact source patch</a> · <a href="verification.json">Focused results</a></p><section><h2>Unchanged F1 / new F2 natives</h2><div class="pair">'
    for key,file,title in [('F1','F1/originals/F1-similar-form-different-material.png','F1 · unchanged original'),('F2','originals/F2-refined-composition.png','F2 · one controlled edit')]:page+=f'<div><h3>{title}</h3><a href="artwork/{file}"><img src="artwork/{file}" alt="{title}"></a><details><summary>Inspect native 1536×1024 pixels</summary><div class="native"><img src="artwork/{file}" alt="{title} native; scroll to inspect"></div></details></div>'
    page+='</div></section><section><h2>At 320 pixels</h2><div class="small"><div><p>F1</p><img src="artwork/F1/renditions/eruptions-320.webp" alt="Original F1 at320 pixels"></div><div><p>F2</p><img src="artwork/renditions/eruptions-320.webp" alt="Refined F2 at320 pixels"></div></div><p>F1’s cut cloth boundary remains unchanged and requires an owner exception if chosen. F2 closes that boundary; no new concept, objects, clinical comparison or treatment result is introduced.</p></section><section><h2>Same actual Wagtail article layout</h2><label>Viewport <select id="width"><option>1440</option><option>768</option><option>390</option><option>320</option></select></label><div class="pair">'
    for key in ['F1','F2']:page+=f'<div><h3>{key}</h3><img data-prefix="final-captures/{key}/eruptions-" src="final-captures/{key}/eruptions-1440.png" alt="Actual {key} private Wagtail page"><details><summary>Complete opening</summary><img data-prefix="final-captures/{key}/opening-" src="final-captures/{key}/opening-1440.png" alt="Complete {key} opening"></details></div>'
    page+='</div><p>Identical clinical information, page HTML, caption, layout, SEO and schema; only the served image differs. Phone order remains Title → Introduction → Author → Read article → Artwork.</p></section><section><h2>Existing inspection with the new asset</h2><div class="pair">'
    for name,label in [('desktop-inspection','F2 mouse inspection, detail, fit, close and reading'),('mobile-inspection','F2 emulated-touch inspection and reading')]:page+=f'<div><video controls preload="metadata" src="{name}.mp4"></video><p>{label}; full H.264 decode verified, not physical-handset certification.</p></div>'
    page+='</div></section><section><h2>Focused F2 performance</h2><table><tr><th>Scenario</th><th>Performance</th><th>Accessibility</th><th>LCP ms</th><th>CLS</th><th>Image bytes</th></tr>'
    for row in performance:page+='<tr>'+''.join(f'<td>{html.escape(str(value))}</td>'for value in[row['scenario'],row['performance'],row['accessibility'],round(row['lcp_ms']),round(row['cls'],5),row['image_transfer_bytes']])+'</tr>'
    page+='</table><p>Cold comparable F2 runs only. F1, Cystic and sitewide accepted audits were not repeated. Raw traces, LCP element and selected rendition are retained.</p><p><a href="source-review.json">Immutable masters, private gates and exact HTML parity</a> · <a href="final-browser/browser-report.json">Responsive, accessibility, keyboard, touch, reduced motion and no-JavaScript checks</a>.</p></section><p>Native browser zoom and physical handsets remain UNVERIFIED. Cystic E2/B, accepted Atlas/Folio, homepage, directories, booking and media holds remain unchanged. No automatic F2 selection, further edit, push, merge, staging, deployment or production CMS modification. Stop for owner creative selection.</p></main><script>document.querySelector("#width").addEventListener("change",e=>document.querySelectorAll("[data-prefix]").forEach(i=>i.src=i.dataset.prefix+e.target.value+".png"))</script></html>'
    (OUT/'review.html').write_text(page,encoding='utf-8')
    package=OUT.parent/f'Aastha-F1-F2-{sha[:7]}-refinement.zip';assert not package.exists();manifest={}
    files=[p for name in ['artwork','documents','final-browser','final-captures','performance']for p in(OUT/name).rglob('*')if p.is_file()]
    files += [OUT/name for name in ['review.html','source.patch','verification.json','source-review.json','unit-final.log','source-final.log','desktop-inspection.mp4','mobile-inspection.mp4']]
    with zipfile.ZipFile(package,'w',zipfile.ZIP_DEFLATED)as z:
        for file in files:
            if file.suffix in{'.db','.sqlite3','.webm'}or'video-raw'in file.parts:continue
            name=file.relative_to(OUT).as_posix();data=file.read_bytes();z.writestr(name,data);manifest[name]=hashlib.sha256(data).hexdigest()
        for name in git('diff','--name-only',BASE,'HEAD').decode().splitlines():
            data=(ROOT/name).read_bytes();z.writestr('source/'+name,data);manifest['source/'+name]=hashlib.sha256(data).hexdigest()
        z.writestr('README.txt',f'PRIVATE F1/F2 CONTROLLED REFINEMENT / {sha}\nOpen review.html. Unchanged F1, one native F2 edit, exact sole-input record/prompt/hashes, responsive images, actual matching Wagtail layouts, independent 23/24 scores, focused results and source patch. No automatic selection or publication approval.\nCompact comparison: apply source.patch to accepted f590e41 local source/fixture and place artwork/ at audit-artifacts/eruptions-f1-f2-refinement-2026-11-17/artwork. Existing dependencies and F1/Cystic assets remain in place. No database or patient media included.\n')
        z.writestr('payload-manifest.json',json.dumps({'sourceSha':sha,'files':manifest},indent=2))
    with zipfile.ZipFile(package)as z:assert z.testzip()is None
    Path(str(package)+'.sha256').write_text(hashlib.sha256(package.read_bytes()).hexdigest()+'  '+package.name+'\n',encoding='utf-8');print(package)


if __name__=='__main__':main()
