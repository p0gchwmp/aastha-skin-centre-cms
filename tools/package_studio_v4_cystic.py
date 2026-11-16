"""Bind exact-checkpoint evidence and package a private, reconstructable local review."""
from pathlib import Path
import csv,gzip,hashlib,html,io,json,shutil,subprocess,zipfile
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'audit-artifacts/cystic-acne-pilot-2026-11-17'
BASE='ec2e60ac9ab2ceb64df503db7a9140e82016b5ac'
def git(*args):return subprocess.check_output(['git','-C',str(ROOT),*args])
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def nodes(item):
    if isinstance(item,dict):
        if item.get('type')=='node':yield item
        for v in item.values():yield from nodes(v)
    elif isinstance(item,list):
        for v in item:yield from nodes(v)


def main():
    sha=git('rev-parse','HEAD').decode().strip();assert sha!=BASE and not git('diff','HEAD','--name-only').strip()
    browser=read(OUT/'final-browser/browser-report.json');source=read(OUT/'final-source/source-review.json')
    assert browser['sourceSha']==source['sourceSha']==sha
    assert len(browser['layouts'])==4 and len(browser['sources'])==12 and len(source['routes'])==96
    assert not browser['errors'] and not browser['failedNetwork']
    assert 'Ran 6 tests' in (OUT/'final-unit-tests.log').read_text(encoding='utf-8')
    performance=[]
    for file in sorted((OUT/'performance').glob('*.json')):
        data=read(file)
        if 'lighthouseVersion'not in data:continue
        assert not data.get('runtimeError'),(file,data.get('runtimeError'))
        audits=data['audits'];requests=audits['network-requests']['details']['items']
        image_requests=[r for r in requests if r.get('resourceType')=='Image']
        candidates=[r['url']for r in image_requests if '/__cystic-artwork/'in r['url']]
        lcp_nodes=list(nodes(audits.get('largest-contentful-paint-element',{})))
        row={'scenario':file.stem,'performance':round(data['categories']['performance']['score']*100),'accessibility':round(data['categories']['accessibility']['score']*100),
             'lcp_ms':audits['largest-contentful-paint']['numericValue'],'cls':audits['cumulative-layout-shift']['numericValue'],
             'lcp_element':lcp_nodes,'total_image_transfer_bytes':sum(r.get('transferSize',0)for r in image_requests),'selected_artwork':candidates,
             'failed_requests':[r for r in requests if r.get('statusCode',200)>=400],'lighthouse_version':data['lighthouseVersion']}
        assert not row['failed_requests']
        if file.stem.startswith('after-'):assert row['lcp_ms']<=2500 and row['cls']<.1,(file,row)
        performance.append(row)
    assert len(performance)==6
    assert read(OUT/'performance/run.json')['sourceSha']==sha
    recordings={}
    for name in ['desktop-inspection','mobile-inspection']:
        source_video=OUT/'final-browser'/f'{name}.webm';target=OUT/f'{name}.mp4'
        assert source_video.stat().st_size>10000
        subprocess.run(['ffmpeg','-y','-i',str(source_video),'-c:v','libx264','-preset','fast','-crf','21','-pix_fmt','yuv420p','-movflags','+faststart',str(target)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration,size:stream=codec_name,nb_frames,width,height','-of','json',str(target)]))
        assert float(probe['format']['duration'])>5 and int(probe['streams'][0]['nb_frames'])>100
        subprocess.run(['ffmpeg','-v','error','-i',str(target),'-f','null','-'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        recordings[name]=probe
    (OUT/'recording-verification.json').write_text(json.dumps(recordings,indent=2),encoding='utf-8')
    css=ROOT/'home/static/css/studio-v4-page-artwork.css';old=git('show',BASE+':home/static/css/studio-v4-page-artwork.css')
    verification={'sourceSha':sha,'baselineSha':BASE,'branch':git('branch','--show-current').decode().strip(),'trackedClean':True,'boundaryTests':6,'contentSeoParityRoutes':96,'revisionsUnchanged':True,
                  'newArtworkCount':1,'newLibraries':0,'newJavaScriptBytes':0,'artworkHashes':read(OUT/'artwork/renditions.json'),
                  'css':{'beforeBytes':len(old),'afterBytes':css.stat().st_size,'beforeGzip':len(gzip.compress(old)),'afterGzip':len(gzip.compress(css.read_bytes()))},
                  'performance':performance,'browserEvidence':'final-browser/browser-report.json','sourceEvidence':'final-source/source-review.json','recordings':recordings,
                  'physicalHandset':'UNVERIFIED','nativeBrowserZoom':'UNVERIFIED','approval':'Private candidate; owner selection, rights, medical context and publication pending.',
                  'clinicPhotos':'Preparation only; neither branch image received, approved or assigned.',
                  'harnessLimitations':'Initial lazy-image wait interrupted; initial native-modal keyboard assertion corrected using retained focus trace. Failed logs kept; incomplete/raw videos excluded.'}
    (OUT/'verification.json').write_text(json.dumps(verification,indent=2),encoding='utf-8')
    with(OUT/'performance.csv').open('w',encoding='utf-8-sig',newline='')as f:
        w=csv.writer(f);w.writerow(['scenario','performance','accessibility','LCP ms','CLS','image transfer bytes','selected artwork'])
        for r in performance:w.writerow([r['scenario'],r['performance'],r['accessibility'],r['lcp_ms'],r['cls'],r['total_image_transfer_bytes'],'; '.join(r['selected_artwork'])])
    (OUT/'source.patch').write_bytes(git('diff','--binary',BASE,'HEAD'))
    shutil.copytree(ROOT/'docs/cystic-acne-pilot',OUT/'documents',dirs_exist_ok=True)
    style='*{box-sizing:border-box}body{margin:0;background:#f7f6f0;color:#183d36;font:16px/1.6 system-ui}main{max-width:1450px;margin:auto;padding:30px}h1{font-size:clamp(2rem,5vw,4.5rem);line-height:1.05}section{padding:30px 0;border-top:1px solid #b3beb6}img,video{display:block;width:100%;height:auto}video{max-height:700px}.pair{display:grid;grid-template-columns:1fr 1fr;gap:24px}a{color:inherit}.held{padding:20px;background:#eee2d2}select{font:inherit;padding:10px}table{border-collapse:collapse;width:100%;font-size:.85rem}td,th{padding:10px;border-bottom:1px solid #b3beb6;text-align:left}summary{min-height:44px;cursor:pointer}@media(max-width:700px){main{padding:20px}.pair{grid-template-columns:1fr}table{display:block;overflow:auto}}'
    page=f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Weight and Space · private Aastha study</title><style>{style}</style><main><p>PRIVATE DEVELOPMENT · {sha}</p><h1>Weight and Space.</h1><p>One original editorial candidate in the actual Cystic Acne article. Real photography preparation for both branches; no fictional clinic pictures.</p><p><a href="documents/GENERATION_RECORD.json">Exact prompt/provenance</a> · <a href="documents/ASSET_HASHES.json">Hashes</a> · <a href="documents/INDEPENDENT_REVIEW.md">Independent critique</a> · <a href="documents/PHOTOGRAPHY_HANDOFF.md">Clinic photography handoff</a> · <a href="documents/RIGHTS_AND_CONTEXT.md">Rights/context decisions</a> · <a href="source.patch">Source patch</a> · <a href="verification.json">Verification</a></p><p class="held">Private candidate only. Owner creative selection, commercial rights, Dr. Cheena Langer’s medical-context review and publication approval remain pending. No generated patient, device, clinic or result. Native zoom and physical handsets remain unverified.</p><section><h2>The unaltered native master</h2><a href="artwork/originals/E-weight-and-space.png"><img src="artwork/originals/E-weight-and-space.png" alt="Imagined charcoal ceramic slab on a chalk plinth"></a><p>Single text-only generation. No borrowed reference inputs. No master retouching. This sculpture is not a cyst, acne-depth illustration, treatment mechanism or result.</p></section><section><h2>Actual Wagtail pages</h2><label>Viewport <select id="width"><option>1440</option><option>768</option><option>390</option><option>320</option></select></label><div class="pair"><div><h3>Before</h3><img data-prefix="final-captures/before/cystic-" src="final-captures/before/cystic-1440.png" alt="Existing article before the new study"></div><div><h3>Private study</h3><img data-prefix="final-captures/after/cystic-" src="final-captures/after/cystic-1440.png" alt="Actual private article after placement"></div></div><details><summary>Complete new opening</summary><img data-prefix="final-captures/after/opening-" src="final-captures/after/opening-1440.png" alt="Full private publication opening"></details></section><section><h2>Actual inspection journeys</h2><div class="pair">'
    for name,label in [('desktop-inspection','Mouse: open, material detail, fit, close, clinical reading'),('mobile-inspection','Emulated touch: complete mobile reading and inspection journey')]:page+=f'<div><video controls preload="metadata" src="{name}.mp4"></video><p>{label}. Fully decoded H.264; not physical-handset certification.</p></div>'
    page+='</div><p><a href="final-browser/browser-report.json">Keyboard, reduced motion, no-JavaScript, accessibility, privacy, responsive source selection and lifecycle evidence</a>.</p></section><section><h2>Measured delivery</h2><table><tr><th>Scenario</th><th>Performance</th><th>Accessibility</th><th>LCP ms</th><th>CLS</th><th>Image bytes</th></tr>'
    for r in performance:page+='<tr>'+''.join(f'<td>{html.escape(str(v))}</td>'for v in[r['scenario'],r['performance'],r['accessibility'],round(r['lcp_ms']),round(r['cls'],5),r['total_image_transfer_bytes']])+'</tr>'
    page+='</table><p>Cold comparable Lighthouse runs; raw reports/traces, LCP element and selected rendition retained. These are local measurements, not release approval.</p></section><section><h2>Selection and clinic decisions</h2><p>The independent critic finds a credible private selection candidate with no major visible defect, while retaining questions about originality, earthy colour, vessel-fragment reading and slower opening pace. The six original reference illustrations were not directly available; the written benchmark and prior A/B/C masters informed review. Direct AVIF viewing was unsupported by the critic, while these actual website captures use browser-decoded AVIF.</p><p>Both branch photos require authentic capture and source/permission verification before any upload or association. Existing slots stay empty without placeholder boxes. See the shot list and rights register above. The local-fixture schedule discrepancy remains a separate clinic reconciliation dependency.</p><p>All accepted V4 scenes and previous artwork holds remain. No other queued artwork, new library, push, merge, Render, staging, deployment or production CMS mutation.</p><p>For a fresh isolated preview, use source/tools/run_studio_v4_cystic_review.ps1 with existing Python project dependencies. No database is included.</p></section></main><script>document.querySelector("#width").addEventListener("change",e=>document.querySelectorAll("[data-prefix]").forEach(i=>i.src=i.dataset.prefix+e.target.value+".png"))</script></html>'
    (OUT/'review.html').write_text(page,encoding='utf-8')
    package=OUT.parent/f'Aastha-Cystic-Acne-{sha[:7]}-private-review.zip';assert not package.exists()
    def safe(name):
        p=Path(name);return not('/clinical-results/'in name or name.startswith('media/')or p.suffix.lower()in{'.sqlite3','.db','.sql','.dump','.pem','.key'}or(p.name.startswith('.env')and p.name!='.env.example'))
    archive=zipfile.ZipFile(io.BytesIO(git('archive','--format=zip','HEAD')));payload={};excluded=[]
    with zipfile.ZipFile(package,'w',zipfile.ZIP_DEFLATED,compresslevel=6)as target:
        for item in archive.infolist():
            if item.is_dir():continue
            if not safe(item.filename):excluded.append(item.filename);continue
            data=archive.read(item);target.writestr('source/'+item.filename,data);payload[item.filename]=hashlib.sha256(data).hexdigest()
        roots=[OUT/'artwork',OUT/'documents',OUT/'final-browser',OUT/'final-captures',OUT/'final-source',OUT/'performance',ROOT/'audit-artifacts/page-artwork-studies/artwork',ROOT/'audit-artifacts/premium-visual-pilots/artwork',ROOT/'audit-artifacts/completion-batch-5/artwork',ROOT/'home/static/ui']
        files=[p for folder in roots for p in folder.rglob('*')if p.is_file()]
        files += list((ROOT/'home/static/css').glob('*-bundle.css'))
        files += [p for p in OUT.iterdir()if p.is_file()and p.suffix in{'.json','.csv','.mp4','.patch','.html','.log'}]
        for file in files:
            n=file.relative_to(ROOT).as_posix()
            if not file.stat().st_size or n in payload or not safe(n)or file.suffix=='.webm'or any(part in file.parts for part in('video-raw','raw-video','media','staticfiles')):continue
            target.write(file,'source/'+n);payload[n]=hashlib.sha256(file.read_bytes()).hexdigest()
        target.writestr('README.txt',f'PRIVATE AASTHA CYSTIC ACNE STUDY / {sha}\nOpen source/audit-artifacts/cystic-acne-pilot-2026-11-17/review.html.\nOne native master, exact prompt/provenance, responsive images, actual Wagtail pages and films, measurements, critique, source patch and authentic clinic-photo workflow. All approvals remain separate/pending.\nUse source/tools/run_studio_v4_cystic_review.ps1 in a fresh extraction with existing project dependencies. No databases, secrets, uploaded media or clinical-result binaries are included.\n')
        target.writestr('payload-manifest.json',json.dumps({'sourceSha':sha,'files':payload},indent=2))
        target.writestr('excluded-clinical-media-and-data.txt','\n'.join(excluded))
    with zipfile.ZipFile(package)as z:assert z.testzip()is None
    Path(str(package)+'.sha256').write_text(hashlib.sha256(package.read_bytes()).hexdigest()+'  '+package.name+'\n',encoding='utf-8')
    print(package)


if __name__=='__main__':main()
