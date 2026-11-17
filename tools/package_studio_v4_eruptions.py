"""Compact held-candidate review with actual page evidence and selected Cystic ledger."""
from pathlib import Path
import hashlib,html,json,shutil,subprocess,zipfile
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'audit-artifacts/acne-like-eruptions-pilot-2026-11-17';DOC=ROOT/'docs/acne-like-eruptions-pilot'
BASE='f9461a809451c6e491626f3921bcd705a4c4f086'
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
    assert len(browser['layouts'])==4 and len(browser['sources'])==12 and not browser['errors']and not browser['failedNetwork']
    assert 'Ran 2 tests'in(OUT/'unit-final.log').read_text(encoding='utf-8')
    assert '23/30'in(DOC/'INDEPENDENT_REVIEW.md').read_text(encoding='utf-8')
    performance=[]
    for file in sorted((OUT/'performance').glob('*.json')):
        data=read(file)
        if 'lighthouseVersion'not in data:continue
        assert not data.get('runtimeError'),(file,data.get('runtimeError'))
        a=data['audits'];requests=a['network-requests']['details']['items'];images=[r for r in requests if r.get('resourceType')=='Image']
        row={'scenario':file.stem,'performance':round(data['categories']['performance']['score']*100),'accessibility':round(data['categories']['accessibility']['score']*100),'lcp_ms':a['largest-contentful-paint']['numericValue'],'cls':a['cumulative-layout-shift']['numericValue'],'lcp_element':list(nodes(a.get('largest-contentful-paint-element',{}))),'image_transfer_bytes':sum(r.get('transferSize',0)for r in images),'selected_artwork':[r['url']for r in images if '/__eruptions-artwork/'in r['url']],'network_failures':[r for r in requests if r.get('statusCode',200)>=400]}
        assert not row['network_failures']
        if file.stem.startswith('after-'):assert row['lcp_ms']<=2500 and row['cls']<.1,(file,row)
        performance.append(row)
    assert len(performance)==5
    recordings={}
    for name in ['desktop-inspection','mobile-inspection']:
        raw=OUT/'final-browser'/f'{name}.webm';target=OUT/f'{name}.mp4';assert raw.stat().st_size>10000
        subprocess.run(['ffmpeg','-y','-i',str(raw),'-c:v','libx264','-preset','fast','-crf','21','-pix_fmt','yuv420p','-movflags','+faststart',str(target)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration,size:stream=codec_name,nb_frames,width,height','-of','json',str(target)]))
        assert float(probe['format']['duration'])>5 and int(probe['streams'][0]['nb_frames'])>100
        subprocess.run(['ffmpeg','-v','error','-i',str(target),'-f','null','-'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);recordings[name]=probe
    verification={'sourceSha':sha,'baseline':BASE,'trackedClean':True,'generationCalls':1,'refinementCalls':0,'independentScore':23,'creativeThreshold':24,'creativeDisposition':'HOLD: missing linen boundary; owner exception or authorized revision required. Technical results do not clear creative gate.','cysticSelection':'E2/B private; E1 archived, both preserved; no redesign/performance rerun','boundaryTests':2,'sourceEvidence':'source-review.json','browserEvidence':'final-browser/browser-report.json','performance':performance,'recordings':recordings,'newLibraries':0,'medicalContext':'PENDING','commercialRights':'PENDING','publication':'NOT AUTHORIZED','nativeZoom':'UNVERIFIED','physicalHandsets':'UNVERIFIED'}
    (OUT/'verification.json').write_text(json.dumps(verification,indent=2),encoding='utf-8');(OUT/'source.patch').write_bytes(git('diff','--binary',BASE,'HEAD'))
    shutil.copytree(DOC,OUT/'documents',dirs_exist_ok=True)
    shutil.copyfile(ROOT/'docs/cystic-final-comparison/CREATIVE_COMPARISON.md',OUT/'documents/CYSTIC_SELECTION_LEDGER.md')
    style='*{box-sizing:border-box}body{margin:0;background:#f7f6f0;color:#183d36;font:16px/1.6 system-ui}main{overflow-wrap:anywhere;max-width:1450px;margin:auto;padding:30px}h1{font-size:clamp(2rem,5vw,4rem);line-height:1.05}section{border-top:1px solid #b3beb6;padding:30px 0}.pair{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:24px}img,video{display:block;width:100%;height:auto}video{max-height:650px}a{color:inherit}.held{padding:20px;background:#eee1d0}select{font:inherit;padding:10px}.native{overflow:auto}.native img{width:1536px;max-width:none}summary{min-height:44px;cursor:pointer}table{width:100%;border-collapse:collapse;font-size:.85rem}td,th{border-bottom:1px solid #bcc5be;padding:10px;text-align:left}@media(max-width:700px){main{padding:20px}.pair{grid-template-columns:minmax(0,1fr)}table{display:block;overflow:auto}}'
    page=f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Aastha · Similar Form, Different Material</title><style>{style}</style><main><p>PRIVATE INITIAL CANDIDATE · {sha}</p><h1>Similar Form,<br>Different Material.</h1><p>One original F1 candidate on the actual Acne-Like Eruptions Wagtail page. The owner-selected Cystic E2/B presentation remains unchanged.</p><p class="held"><strong>Creative HOLD · independent score 23/30, below 24.</strong> The linen exits the native right boundary and the porcelain tip has tight headroom. Both materials remain identifiable, but the complete-forms brief is unmet. Accepting this crop needs an explicit owner exception; revision needs authorization. No replacement or retouch was generated. Medical context, commercial rights, owner selection and publication remain pending.</p><p><a href="documents/INDEPENDENT_REVIEW.md">Unedited independent critique</a> · <a href="documents/GENERATION_RECORD.json">Exact prompt/provenance</a> · <a href="documents/ASSET_HASHES.json">Native/rendition hashes</a> · <a href="documents/RIGHTS_AND_CLINICAL_LEDGER.md">Rights/context ledger</a> · <a href="documents/CYSTIC_SELECTION_LEDGER.md">Recorded E2 selection</a> · <a href="source.patch">Exact source patch</a> · <a href="verification.json">Verification</a></p><section><h2>Unaltered native master</h2><a href="artwork/originals/F1-similar-form-different-material.png"><img src="artwork/originals/F1-similar-form-different-material.png" alt="Imagined folded porcelain intertwined with ink-blue woven linen"></a><details><summary>Inspect native pixels</summary><div class="native"><img src="artwork/originals/F1-similar-form-different-material.png" alt="Native1536px art; scroll to inspect"></div></details><p>One text-only generation, no reference-image inputs or automatic refinement. Full available native frame preserved; no claim that the missing linen boundary has been restored.</p></section><section><h2>Actual website before / private pilot</h2><label>Viewport <select id="width"><option>1440</option><option>768</option><option>390</option><option>320</option></select></label><div class="pair"><div><h3>Before · shared hair study</h3><img data-prefix="final-captures/before/eruptions-" src="final-captures/before/eruptions-1440.png" alt="Website before F1"></div><div><h3>After · one integrated material scene</h3><img data-prefix="final-captures/after/eruptions-" src="final-captures/after/eruptions-1440.png" alt="Actual private Wagtail pilot"><details><summary>Complete opening</summary><img data-prefix="final-captures/after/opening-" src="final-captures/after/opening-1440.png" alt="Complete opening at selected viewport"></details></div></div><p>Published clinical content, metadata, schema and reading action preserved. No diagnostic material labels, symptom comparison, before/after result or medical mechanism. Phones retain text and reading access before art.</p></section><section><h2>Actual inspection journeys</h2><div class="pair">'
    for name,label in [('desktop-inspection','Mouse: open, detail, fit, close, read'),('mobile-inspection','Emulated touch: full inspection and reading journey')]:page+=f'<div><video controls preload="metadata" src="{name}.mp4"></video><p>{label}. Complete H.264 decode verified; not physical-device certification.</p></div>'
    page+='</div><p><a href="final-browser/browser-report.json">Responsive/keyboard/reduced-motion/no-JavaScript/accessibility/teardown report</a> · <a href="source-review.json">One-article content parity, native hashes, E1/E2 preservation and private gates</a>.</p></section><section><h2>Measured technical delivery</h2><table><tr><th>Scenario</th><th>Performance</th><th>Accessibility</th><th>LCP ms</th><th>CLS</th><th>Image bytes</th></tr>'
    for row in performance:page+='<tr>'+''.join(f'<td>{html.escape(str(v))}</td>'for v in[row['scenario'],row['performance'],row['accessibility'],round(row['lcp_ms']),round(row['cls'],5),row['image_transfer_bytes']])+'</tr>'
    page+='</table><p>Cold comparable new-page runs, with raw reports/traces and actual selected rendition retained. Cystic performance was not retested. Green technical checks do not convert 23/30 into a creative pass.</p></section><section><h2>Selected Cystic artwork and remaining decisions</h2><p>E2 — The Narrow Bearing / desktop B is selected privately. E1 is archived, not selected. Both originals, derivatives, hashes and generation records are unchanged. Dr. Langer must still assess bone/teeth/instrument/inappropriate-mechanism associations. No cyst-depth, inflammatory-damage, skin-structure or treatment-response interpretation is authorized. Commercial rights remain pending; public publication is not authorized.</p><p>F1 is for owner review on creative hold. No automatic crop extension or replacement is scheduled. The two-branch photography handoff is accepted and unchanged; no photos or placeholders are added. Native browser zoom and physical handsets remain UNVERIFIED. No push, merge, Render, staging, deployment or production CMS change.</p></section></main><script>document.querySelector("#width").addEventListener("change",e=>document.querySelectorAll("[data-prefix]").forEach(i=>i.src=i.dataset.prefix+e.target.value+".png"))</script></html>'
    (OUT/'review.html').write_text(page,encoding='utf-8')
    package=OUT.parent/f'Aastha-Eruptions-{sha[:7]}-private-review.zip';assert not package.exists();manifest={}
    files=[p for name in ['artwork','documents','final-browser','final-captures','performance']for p in(OUT/name).rglob('*')if p.is_file()]
    files += [OUT/name for name in ['review.html','source.patch','verification.json','source-review.json','unit-final.log','source-final.log','desktop-inspection.mp4','mobile-inspection.mp4']]
    with zipfile.ZipFile(package,'w',zipfile.ZIP_DEFLATED)as z:
        for file in files:
            if file.suffix in{'.db','.sqlite3','.webm'}or'video-raw'in file.parts:continue
            name=file.relative_to(OUT).as_posix();data=file.read_bytes();z.writestr(name,data);manifest[name]=hashlib.sha256(data).hexdigest()
        for name in git('diff','--name-only',BASE,'HEAD').decode().splitlines():
            data=(ROOT/name).read_bytes();z.writestr('source/'+name,data);manifest['source/'+name]=hashlib.sha256(data).hexdigest()
        z.writestr('README.txt',f'PRIVATE ACNE-LIKE ERUPTIONS INITIAL PILOT / {sha}\nOpen review.html. One native F1, exact generation records, responsive images, actual Wagtail captures and films, independent 23/30 creative HOLD, clinical/rights ledger, selected Cystic E2/B record, focused measurements and source.patch.\nCompact review: apply source.patch to the accepted f9461a8 local source/fixture and copy artwork/ to audit-artifacts/acne-like-eruptions-pilot-2026-11-17/artwork. Existing dependencies suffice. No database or patient media included. No Cystic performance rerun, production mutation or publication approval.\n')
        z.writestr('payload-manifest.json',json.dumps({'sourceSha':sha,'files':manifest},indent=2))
    with zipfile.ZipFile(package)as z:assert z.testzip()is None
    Path(str(package)+'.sha256').write_text(hashlib.sha256(package.read_bytes()).hexdigest()+'  '+package.name+'\n',encoding='utf-8');print(package)


if __name__=='__main__':main()
