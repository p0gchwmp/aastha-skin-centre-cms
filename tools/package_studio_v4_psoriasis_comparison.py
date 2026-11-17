"""Compact source-bound G1/G2 comparison; no automatic selection."""
from pathlib import Path
import hashlib,html,json,shutil,subprocess,zipfile

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'audit-artifacts/psoriasis-g1-g2-comparison-2026-11-17';DOC=ROOT/'docs/psoriasis-g1-g2-comparison'
BASE='ee1a941a3f08091d1d29d09647f8289346ac6384'
def git(*args):return subprocess.check_output(['git','-C',str(ROOT),*args])
def read(file):return json.loads(file.read_text(encoding='utf-8-sig'))
def nodes(value):
    if isinstance(value,dict):
        if value.get('type')=='node':yield value
        for item in value.values():yield from nodes(item)
    elif isinstance(value,list):
        for item in value:yield from nodes(item)


def main():
    sha=git('rev-parse','HEAD').decode().strip();assert sha!=BASE and not git('diff','HEAD','--name-only').strip()
    source=read(OUT/'source-review.json');browser=read(OUT/'final-browser/browser-report.json');captures=read(OUT/'final-captures/layouts.json');run=read(OUT/'performance/run.json')
    assert source['sourceSha']==browser['sourceSha']==captures['sourceSha']==run['sourceSha']==sha
    assert not source['trackedDirty'] and not run['trackedDirty']
    assert not browser['errors'] and not browser['failedNetwork'] and len(browser['layouts'])==4 and len(browser['sources'])==12
    assert len(captures['layouts'])==8 and not captures['errors']
    assert 'Ran 1 test' in (OUT/'unit-final.log').read_text() and '\nOK' in (OUT/'unit-final.log').read_text()
    performance=[]
    for file in sorted((OUT/'performance').glob('*.json')):
        data=read(file)
        if 'lighthouseVersion' not in data:continue
        assert not data.get('runtimeError'),(file,data.get('runtimeError'))
        a=data['audits'];requests=a['network-requests']['details']['items'];images=[r for r in requests if r.get('resourceType')=='Image']
        row={'scenario':file.stem,'performance':round(data['categories']['performance']['score']*100),'accessibility':round(data['categories']['accessibility']['score']*100),'lcp_ms':a['largest-contentful-paint']['numericValue'],'cls':a['cumulative-layout-shift']['numericValue'],'lcp_element':list(nodes(a.get('largest-contentful-paint-element',{}))),'image_transfer_bytes':sum(r.get('transferSize',0)for r in images),'selected_artwork':[{'url':r['url'],'bytes':r.get('transferSize',0)}for r in images if '/__psoriasis-artwork/'in r['url']],'failures':[r for r in requests if r.get('statusCode',200)>=400]}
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
    decision=read(DOC/'CREATIVE_DECISION.json')
    verification={'sourceSha':sha,'baseline':BASE,'trackedClean':True,'generationCalls':1,'sourceImageInputs':0,'refinements':0,'independentScores':decision['scores'],'creativeThreshold':24,'recommendation':decision['recommendation'],'ownerSelection':'PENDING; G1/G2 not automatically selected','performance':performance,'recordings':recordings,'newCandidateUnitTests':1,'medicalContext':'PENDING','commercialRights':'PENDING','publicPublication':'NOT AUTHORIZED','nativeZoom':'UNVERIFIED','physicalHandsets':'UNVERIFIED','actualScreenReaderSession':'UNVERIFIED'}
    (OUT/'verification.json').write_text(json.dumps(verification,indent=2),encoding='utf-8');(OUT/'source.patch').write_bytes(git('diff','--binary',BASE,'HEAD'))
    shutil.copytree(DOC,OUT/'documents',dirs_exist_ok=True)
    for name in ['docs/psoriasis-artwork-pilot/GENERATION_RECORD.json','docs/psoriasis-artwork-pilot/ASSET_HASHES.json','docs/psoriasis-artwork-pilot/INDEPENDENT_REVIEW.md','audit-artifacts/psoriasis-artwork-pilot-2026-11-17/verification.json']:
        dest=OUT/'prior-G1-records'/Path(name).name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/name,dest)
    style='*{box-sizing:border-box}body{margin:0;background:#f8f5ee;color:#183c36;font:16px/1.65 system-ui}main{max-width:1400px;margin:auto;padding:30px;overflow-wrap:anywhere}h1{font-size:clamp(2rem,5vw,4rem);line-height:1.1}section{border-top:1px solid #b4bcb9;margin-top:32px;padding:24px 0}.pair{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:24px}img,video{display:block;width:100%;height:auto}video{max-height:650px}.native{overflow:auto}.native img{width:1536px;max-width:none}a{color:inherit}summary,select{padding:10px;min-height:44px;cursor:pointer}select{font:inherit}.hold{background:#eee1cd;padding:20px}table{border-collapse:collapse;width:100%;font-size:.85rem}td,th{padding:10px;border-bottom:1px solid #b9c2bb;text-align:left}.phone{max-width:320px}@media(max-width:700px){main{padding:20px}.pair{grid-template-columns:minmax(0,1fr)}table{display:block;overflow:auto}}'
    scores=decision['scores'];recommendation=html.escape(decision['recommendation'])
    page=f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Aastha · G1 / G2 private comparison</title><style>{style}</style><main><p>PRIVATE OWNER COMPARISON · {sha}</p><h1>Ink. Space. Identity.</h1><p class="hold"><strong>Independent G1 {scores["G1"]}/30; G2 {scores["G2"]}/30. Threshold24/30.</strong> Recommendation: {recommendation}. Owner selection remains pending. No automatic replacement and no further generation.</p><p>G1 remains an unselected private original. G2 is one fresh text-only generation, without G1/reference image inputs or refinement. F2 and Cystic E2/B remain privately selected. Medical-context and commercial rights remain pending; publication is NOT AUTHORIZED.</p><p><a href="documents/INDEPENDENT_COMPARISON.md">Independent comparison and limits</a> · <a href="documents/GENERATION_RECORD.json">Exact G2 prompt/provenance</a> · <a href="documents/ASSET_HASHES.json">G2 hashes</a> · <a href="prior-G1-records/GENERATION_RECORD.json">Original G1 provenance</a> · <a href="source-review.json">G1 integrity and clinical/SEO parity</a> · <a href="documents/RIGHTS_AND_DECISIONS.md">Rights/medical holds</a> · <a href="source.patch">Exact source patch</a> · <a href="verification.json">Focused results</a></p><section><h2>Native originals, unchanged</h2><div class="pair">'
    for key,file,title in [('G1','G1/originals/G1-intervals-in-blue.png','Intervals in Blue'),('G2','originals/G2-the-space-between.png','The Space Between')]:
        page+=f'<div><h3>{key} · {title}</h3><a href="artwork/{file}"><img src="artwork/{file}" alt="Full {key} original print"></a><details><summary>Native1536×1024 pixels; scroll to inspect</summary><div class="native"><img src="artwork/{file}" alt="{key} native-pixel inspection"></div></details></div>'
    page+='</div><p>One continuous mass and unequal openings replace G1’s crossed bands. All images remain full-frame. The independent report assesses originality, material craft and possible anatomical associations separately; no clinical meaning or clearance is inferred.</p><h3>At320 pixels</h3><div class="pair">'
    for key,prefix in [('G1','G1/'),('G2','')]:page+=f'<div><p>{key}</p><img class="phone" src="artwork/{prefix}renditions/psoriasis-320.webp" alt="Complete {key} at320 pixels"></div>'
    page+='</div></section><section><h2>Same actual Wagtail guide · G1 / G2</h2><p>Psoriasis Treatment in Jammu · /treatments/psoriasis-treatment/</p><label>Viewport <select id="width"><option>1440</option><option>768</option><option>390</option><option>320</option></select></label><div class="pair">'
    for key,label in [('G1','G1 · preserved original'),('G2','G2 · one fresh comparison')]:
        page+=f'<div><h3>{label}</h3><img data-prefix="final-captures/{key}/psoriasis-" src="final-captures/{key}/psoriasis-1440.png" alt="Actual {label} page"><details><summary>Complete opening</summary><img data-prefix="final-captures/{key}/opening-" src="final-captures/{key}/opening-1440.png" alt="Complete {key} opening"></details></div>'
    page+='</div><p>Published clinical prose, title, author/reviewer, metadata, schema and contents remain unchanged. Phones: title → introductory guidance → read/request actions → optional print. All sixteen page/opening captures are available.</p></section><section><h2>Existing optional inspection</h2><div class="pair">'
    for name,label in [('desktop-inspection','Mouse: open, material detail, pan, fit, close, read'),('mobile-inspection','Emulated touch: complete inspection and return to reading')]:page+=f'<div><video controls preload="metadata" src="{name}.mp4"></video><p>{label}. Full recordings decoded and verified; not physical-device certification.</p></div>'
    page+='</div><p><a href="final-browser/browser-report.json">Responsive, WCAG AA, keyboard/Escape/focus, touch, reduced-motion, Pause, no-JS, larger-text/short-screen and lifecycle report</a>.</p></section><section><h2>Focused performance · new G2 only</h2><table><tr><th>Run</th><th>Performance</th><th>Accessibility</th><th>LCP ms</th><th>CLS</th><th>Image bytes</th></tr>'
    for row in performance:page+='<tr>'+''.join(f'<td>{html.escape(str(v))}</td>'for v in [row['scenario'],row['performance'],row['accessibility'],round(row['lcp_ms']),round(row['cls'],5),row['image_transfer_bytes']])+'</tr>'
    page+='</table><p>Three comparable cold mobile runs and one desktop run. Raw Lighthouse traces retain selected rendition, transfer and LCP-element evidence. Accepted G1/F2/Cystic/sitewide audits were not repeated. <a href="prior-G1-records/verification.json">Historical accepted G1 measurements</a> retain their original source SHA; they are not fresh G2 results.</p></section><p>Native browser-toolbar zoom, physical handsets and an actual screen-reader session remain UNVERIFIED. No human clinical, commercial-rights or publication approval. No further artwork, push, merge, staging, deployment or production CMS mutation. STOP for owner creative review.</p></main><script>document.querySelector("#width").addEventListener("change",e=>document.querySelectorAll("[data-prefix]").forEach(i=>i.src=i.dataset.prefix+e.target.value+".png"))</script></html>'
    (OUT/'review.html').write_text(page,encoding='utf-8')
    package=OUT.parent/f'Aastha-G1-G2-{sha[:7]}-comparison.zip';assert not package.exists();manifest={}
    files=[p for name in ['artwork','documents','prior-G1-records','final-browser','final-captures','performance']for p in(OUT/name).rglob('*')if p.is_file()]
    files += [OUT/name for name in ['review.html','source.patch','verification.json','source-review.json','unit-final.log','source-final.log','desktop-inspection.mp4','mobile-inspection.mp4']]
    with zipfile.ZipFile(package,'w',zipfile.ZIP_DEFLATED)as z:
        for file in files:
            if file.suffix in {'.db','.sqlite3','.webm'} or 'video-raw' in file.parts:continue
            name=file.relative_to(OUT).as_posix();data=file.read_bytes();z.writestr(name,data);manifest[name]=hashlib.sha256(data).hexdigest()
        for name in git('diff','--name-only',BASE,'HEAD').decode().splitlines():
            data=(ROOT/name).read_bytes();z.writestr('source/'+name,data);manifest['source/'+name]=hashlib.sha256(data).hexdigest()
        z.writestr('README.txt',f'PRIVATE G1/G2 COMPARISON / {sha}\nOpen review.html offline. Both native masters and responsive encodings, exact original generation records, sixteen actual Wagtail compositions, recordings, independent scores, focused G2 evidence and exact source patch. No automatic selection or publication clearance.\nApply source.patch to baselineee1a941 and copy artwork/ to audit-artifacts/psoriasis-g1-g2-comparison-2026-11-17/artwork. Existing G1 art/fixture/dependencies remain prerequisites. No database or patient data included. Comparison profiles: tools.studio_v4_psoriasis_settings (G1) and tools.studio_v4_psoriasis_g2_settings (G2), loopback only.\n')
        z.writestr('payload-manifest.json',json.dumps({'sourceSha':sha,'files':manifest},indent=2))
    with zipfile.ZipFile(package)as z:assert z.testzip()is None
    Path(str(package)+'.sha256').write_text(hashlib.sha256(package.read_bytes()).hexdigest()+'  '+package.name+'\n',encoding='utf-8')
    print(package)


if __name__=='__main__':main()
