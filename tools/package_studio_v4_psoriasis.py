"""Compact source-bound private G1 review, without implying creative approval."""
from pathlib import Path
import hashlib,html,json,shutil,subprocess,zipfile

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'audit-artifacts/psoriasis-artwork-pilot-2026-11-17';DOC=ROOT/'docs/psoriasis-artwork-pilot'
BASE='5148788f41c99a8ef183690886be3c3122760d77'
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
    assert 'Ran 3 tests' in (OUT/'unit-final.log').read_text() and '\nOK' in (OUT/'unit-final.log').read_text()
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
    verification={'sourceSha':sha,'baseline':BASE,'trackedClean':True,'generationCalls':1,'sourceImageInputs':0,'refinements':0,'G1Score':23,'creativeThreshold':24,'G1Recommendation':'REVISE; retain privately below creative gate; no replacement authorized','F2':'Owner-selected PRIVATE candidate; F1 archived unchanged','performance':performance,'recordings':recordings,'boundaryTests':3,'medicalContext':'PENDING','commercialRights':'PENDING','publicPublication':'NOT AUTHORIZED','nativeZoom':'UNVERIFIED','physicalHandsets':'UNVERIFIED','actualScreenReaderSession':'UNVERIFIED'}
    (OUT/'verification.json').write_text(json.dumps(verification,indent=2),encoding='utf-8');(OUT/'source.patch').write_bytes(git('diff','--binary',BASE,'HEAD'))
    shutil.copytree(DOC,OUT/'documents',dirs_exist_ok=True)
    for name in ['docs/eruptions-f1-f2-refinement/RIGHTS_AND_DECISIONS.md','docs/eruptions-f1-f2-refinement/EDIT_RECORD.json','docs/eruptions-f1-f2-refinement/F2_HASHES.json','docs/acne-like-eruptions-pilot/ASSET_HASHES.json']:
        dest=OUT/'prior-art-records'/Path(name).parent.name/Path(name).name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/name,dest)
    style='*{box-sizing:border-box}body{margin:0;background:#f8f5ee;color:#183c36;font:16px/1.65 system-ui}main{max-width:1400px;margin:auto;padding:30px;overflow-wrap:anywhere}h1{font-size:clamp(2rem,5vw,4rem);line-height:1.1}section{border-top:1px solid #b4bcb9;margin-top:32px;padding:24px 0}.pair{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:24px}img,video{display:block;width:100%;height:auto}video{max-height:650px}.native{overflow:auto}.native img{width:1536px;max-width:none}a{color:inherit}summary,select{padding:10px;min-height:44px;cursor:pointer}select{font:inherit}.hold{background:#eee1cd;padding:20px}table{border-collapse:collapse;width:100%;font-size:.85rem}td,th{padding:10px;border-bottom:1px solid #b9c2bb;text-align:left}.phone{max-width:320px}@media(max-width:700px){main{padding:20px}.pair{grid-template-columns:minmax(0,1fr)}table{display:block;overflow:auto}}'
    page=f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Aastha · G1 private review</title><style>{style}</style><main><p>PRIVATE ARTWORK STUDY · {sha}</p><h1>Intervals in Blue</h1><p class="hold"><strong>Independent G1 score23/30, below24/30. REVISE; retain privately.</strong> Persuasive ink/paper and mobile readability; familiar crossed-band vocabulary and an upper band that meets the paper edge. No automatic passing score, selection or replacement. One original generation only.</p><p>F2 is now owner-selected privately; F1 remains preserved as its archived alternative. Clinical-context and commercial rights remain pending for both F2 and G1. Publication and production activation are NOT AUTHORIZED.</p><p><a href="documents/INDEPENDENT_REVIEW.md">Independent critique</a> · <a href="documents/GENERATION_RECORD.json">Exact prompt/provenance</a> · <a href="documents/ASSET_HASHES.json">G1 hashes</a> · <a href="documents/F2_PRIVATE_SELECTION.md">F2 selection</a> · <a href="source-review.json">F1/F2 integrity and clinical/SEO parity</a> · <a href="documents/RIGHTS_AND_CLINICAL_LEDGER.md">Rights/medical holds</a> · <a href="source.patch">Exact source patch</a> · <a href="verification.json">Focused results</a></p><section><h2>One original master</h2><a href="artwork/originals/G1-intervals-in-blue.png"><img src="artwork/originals/G1-intervals-in-blue.png" alt="Full G1 indigo abstract print on chalk paper"></a><details><summary>Native1536×1024 pixels; scroll to inspect</summary><div class="native"><img src="artwork/originals/G1-intervals-in-blue.png" alt="G1 native-pixel inspection"></div></details><p>Unretouched native PNG. The top bleed is present in the original; responsive placement adds no crop. Ink marks do not depict psoriasis, anatomy, disease activity or treatment effects.</p><h3>At320 pixels</h3><img class="phone" src="artwork/renditions/psoriasis-320.webp" alt="Complete G1 at320 pixels"></section><section><h2>Actual Wagtail guide · before / G1</h2><p>Psoriasis Treatment in Jammu · /treatments/psoriasis-treatment/</p><label>Viewport <select id="width"><option>1440</option><option>768</option><option>390</option><option>320</option></select></label><div class="pair">'
    for key,label in [('before','Before · shared fabric image'),('G1','G1 · one private full-frame print')]:
        page+=f'<div><h3>{label}</h3><img data-prefix="final-captures/{key}/psoriasis-" src="final-captures/{key}/psoriasis-1440.png" alt="Actual {label} page"><details><summary>Complete opening</summary><img data-prefix="final-captures/{key}/opening-" src="final-captures/{key}/opening-1440.png" alt="Complete {key} opening"></details></div>'
    page+='</div><p>Published clinical prose, title, author/reviewer, metadata, schema and contents remain unchanged. Phones: title → introductory guidance → read/request actions → optional print. All sixteen page/opening captures are available.</p></section><section><h2>Existing optional inspection</h2><div class="pair">'
    for name,label in [('desktop-inspection','Mouse: open, material detail, pan, fit, close, read'),('mobile-inspection','Emulated touch: complete inspection and return to reading')]:page+=f'<div><video controls preload="metadata" src="{name}.mp4"></video><p>{label}. Full recordings decoded and verified; not physical-device certification.</p></div>'
    page+='</div><p><a href="final-browser/browser-report.json">Responsive, WCAG AA, keyboard/Escape/focus, touch, reduced-motion, Pause, no-JS, larger-text/short-screen and lifecycle report</a>.</p></section><section><h2>Focused performance · G1 only</h2><table><tr><th>Run</th><th>Performance</th><th>Accessibility</th><th>LCP ms</th><th>CLS</th><th>Image bytes</th></tr>'
    for row in performance:page+='<tr>'+''.join(f'<td>{html.escape(str(v))}</td>'for v in [row['scenario'],row['performance'],row['accessibility'],round(row['lcp_ms']),round(row['cls'],5),row['image_transfer_bytes']])+'</tr>'
    page+='</table><p>Three comparable cold mobile runs and one desktop run. Raw Lighthouse traces retain selected rendition, transfer and LCP-element evidence. Accepted F2/Cystic/sitewide audits were not repeated.</p></section><p>Native browser-toolbar zoom, physical handsets and an actual screen-reader session remain UNVERIFIED. No human clinical, commercial-rights or publication approval. No further artwork, push, merge, staging, deployment or production CMS mutation. STOP for owner creative review.</p></main><script>document.querySelector("#width").addEventListener("change",e=>document.querySelectorAll("[data-prefix]").forEach(i=>i.src=i.dataset.prefix+e.target.value+".png"))</script></html>'
    (OUT/'review.html').write_text(page,encoding='utf-8')
    package=OUT.parent/f'Aastha-G1-{sha[:7]}-private-review.zip';assert not package.exists();manifest={}
    files=[p for name in ['artwork','documents','prior-art-records','final-browser','final-captures','performance']for p in(OUT/name).rglob('*')if p.is_file()]
    files += [OUT/name for name in ['review.html','source.patch','verification.json','source-review.json','unit-final.log','source-final.log','desktop-inspection.mp4','mobile-inspection.mp4']]
    with zipfile.ZipFile(package,'w',zipfile.ZIP_DEFLATED)as z:
        for file in files:
            if file.suffix in {'.db','.sqlite3','.webm'} or 'video-raw' in file.parts:continue
            name=file.relative_to(OUT).as_posix();data=file.read_bytes();z.writestr(name,data);manifest[name]=hashlib.sha256(data).hexdigest()
        for name in git('diff','--name-only',BASE,'HEAD').decode().splitlines():
            data=(ROOT/name).read_bytes();z.writestr('source/'+name,data);manifest['source/'+name]=hashlib.sha256(data).hexdigest()
        z.writestr('README.txt',f'PRIVATE G1 STUDY / {sha}\nOpen review.html offline. All original/rendition evidence, actual Wagtail before/after compositions, recordings, provenance and score23/30 REVISE are retained. F2 privately selected; no publication approval.\nCompact source package: apply source.patch to baseline5148788 and copy artwork/ to audit-artifacts/psoriasis-artwork-pilot-2026-11-17/artwork. Existing isolated fixture/dependencies and prior protected art assets remain prerequisites; no private database or patient data included. Run tools.studio_v4_psoriasis_before_settings / tools.studio_v4_psoriasis_settings locally only.\n')
        z.writestr('payload-manifest.json',json.dumps({'sourceSha':sha,'files':manifest},indent=2))
    with zipfile.ZipFile(package)as z:assert z.testzip()is None
    Path(str(package)+'.sha256').write_text(hashlib.sha256(package.read_bytes()).hexdigest()+'  '+package.name+'\n',encoding='utf-8')
    print(package)


if __name__=='__main__':main()
