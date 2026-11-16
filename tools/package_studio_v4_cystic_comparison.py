"""Compact local E1/E2 selection board; no full-site duplication or database."""
from pathlib import Path
import hashlib,html,json,shutil,subprocess,zipfile
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'audit-artifacts/cystic-final-comparison-2026-11-17';DOC=ROOT/'docs/cystic-final-comparison'
BASE='58dd1322a3ffd8dd6fdcf860eb7d52eaa99a7449'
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
    browser=read(OUT/'final-browser/comparison-browser.json');source=read(OUT/'focused-source.json');run=read(OUT/'performance/run.json')
    runtime_sha=browser['sourceSha'];assert runtime_sha==source['sourceSha']==run['sourceSha']
    packaging_changes=git('diff','--name-only',runtime_sha,sha).decode().splitlines()
    assert set(packaging_changes)<={'tools/package_studio_v4_cystic_comparison.py'},packaging_changes
    assert len(browser['layouts'])==8 and not browser['errors'] and not browser['network']
    assert 'Ran 3 tests' in(OUT/'focused-unit.log').read_text(encoding='utf-8')
    performance=[]
    for file in sorted((OUT/'performance').glob('*.json')):
        data=read(file)
        if 'lighthouseVersion'not in data:continue
        assert not data.get('runtimeError'),(file,data.get('runtimeError'))
        a=data['audits'];requests=a['network-requests']['details']['items'];images=[r for r in requests if r.get('resourceType')=='Image']
        row={'scenario':file.stem,'performance':round(data['categories']['performance']['score']*100),'accessibility':round(data['categories']['accessibility']['score']*100),'lcp_ms':a['largest-contentful-paint']['numericValue'],'cls':a['cumulative-layout-shift']['numericValue'],'lcp_element':list(nodes(a.get('largest-contentful-paint-element',{}))),'image_transfer_bytes':sum(r.get('transferSize',0)for r in images),'selected_artwork':[r['url']for r in images if '/__cystic-artwork/'in r['url']],'failures':[r for r in requests if r.get('statusCode',200)>=400]}
        assert row['lcp_ms']<=2500 and row['cls']<.1 and not row['failures'],row
        performance.append(row)
    assert len(performance)==4
    verification={'sourceSha':sha,'runtimeMeasuredAtSha':runtime_sha,'packagingOnlyChangesSinceRuntimeChecks':packaging_changes,'baseline':BASE,'trackedClean':True,'scope':'Focused E2 image and A/B opening only. Accepted engineering audits not repeated.','creativeScores':{'E1':19,'E2':25,'threshold':24,'maximum':30,'authority':'Assistant art-direction assessment; not owner/clinician/rights approval.'},'recommendation':'E2 with desktop B; unchanged phone reading order. Stop for final owner selection.','performance':performance,'browser':'final-browser/comparison-browser.json','source':'focused-source.json','generationCalls':1,'refinementCalls':0,'physicalHandsets':'UNVERIFIED','nativeBrowserZoom':'UNVERIFIED','holds':'Commercial rights, Dr. Langer medical-context review, final owner selection and publication pending.'}
    (OUT/'verification.json').write_text(json.dumps(verification,indent=2),encoding='utf-8');(OUT/'source.patch').write_bytes(git('diff','--binary',BASE,'HEAD'))
    shutil.copytree(DOC,OUT/'documents',dirs_exist_ok=True)
    shutil.copyfile(ROOT/'docs/cystic-acne-pilot/GENERATION_RECORD.json',OUT/'documents/E1_GENERATION_RECORD.json')
    shutil.copyfile(ROOT/'docs/cystic-acne-pilot/ASSET_HASHES.json',OUT/'documents/E1_HASHES.json')
    style='*{box-sizing:border-box}body{margin:0;background:#f7f6f0;color:#183d36;font:16px/1.6 system-ui}main{overflow-wrap:anywhere;max-width:1500px;margin:auto;padding:30px}h1{font-size:clamp(2rem,5vw,4rem);line-height:1.1}.pair{display:grid;grid-template-columns:1fr 1fr;gap:24px}img{display:block;width:100%;height:auto}a{color:inherit}section{border-top:1px solid #b4beb7;padding:30px 0}.small{display:flex;gap:30px;flex-wrap:wrap}.small>div{min-width:0;max-width:100%}.small img{width:320px;max-width:100%}.held{padding:20px;background:#eee3d3}select{font:inherit;padding:10px}table{width:100%;border-collapse:collapse;font-size:.85rem}td,th{border-bottom:1px solid #bcc5be;padding:10px;text-align:left}summary{min-height:44px;cursor:pointer}.native{overflow:auto}.native img{width:1448px;max-width:none}@media(max-width:700px){main{padding:20px}.pair{grid-template-columns:1fr}table{display:block;overflow:auto}}'
    page=f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Aastha · final Cystic Acne comparison</title><style>{style}</style><main><p>PRIVATE CREATIVE COMPARISON · {sha}</p><h1>Weight, opening, bearing.</h1><p>Exactly one fresh E2 generation; E1 preserved. Recommendation: <strong>E2 with desktop B</strong>. Assistant creative scores: E1 19/30, E2 25/30; threshold 24. This is not final owner or medical approval.</p><p><a href="documents/CREATIVE_COMPARISON.md">Full equal-criteria assessment</a> · <a href="documents/GENERATION_RECORD.json">Exact E2 prompt/provenance</a> · <a href="documents/E1_GENERATION_RECORD.json">Preserved E1 record</a> · <a href="documents/E2_HASHES.json">E2 hashes</a> · <a href="source.patch">Exact source patch</a> · <a href="verification.json">Focused verification</a></p><p class="held">E2’s pale pointed support may evoke bone, a tooth root or an instrument-like form; its weight/fragility can imply vulnerability beside a disease heading. Dr. Langer’s context review, owner selection, commercial rights and publication remain pending. No new clinic photos or changes to the accepted photography workflow.</p><section><h2>Both unaltered native originals</h2><div class="pair"><div><h3>E1 · Weight and Space</h3><a href="artwork/E1/originals/E-weight-and-space.png"><img src="artwork/E1/originals/E-weight-and-space.png" alt="E1 slab and rectangular plinth"></a></div><div><h3>E2 · The Narrow Bearing</h3><a href="artwork/originals/E2-the-narrow-bearing.png"><img src="artwork/originals/E2-the-narrow-bearing.png" alt="E2 dark cantilever and delicate ivory arch"></a></div></div><details><summary>E2 at native pixel scale</summary><div class="native"><img src="artwork/originals/E2-the-narrow-bearing.png" alt="Native E2; scroll to inspect full-resolution detail"></div></details><details><summary>E1 at native pixel scale</summary><div class="native"><img src="artwork/E1/originals/E-weight-and-space.png" alt="Native E1; scroll to inspect full-resolution detail"></div></details></section><section><h2>At 320 pixels</h2><div class="small"><div><p>E1 · 19/30</p><img src="artwork/E1/renditions/cystic-320.webp" alt="E1 at320 pixels"></div><div><p>E2 · 25/30</p><img src="artwork/renditions/cystic-320.webp" alt="E2 at320 pixels"></div></div><p>E2 retains the angular silhouette, large void and pale bearing at this size. Its native upper margin is tight and the long shadow runs beyond the right boundary; full-frame placement is retained rather than disguising that limitation.</p></section><section><h2>Actual Wagtail desktop alternatives</h2><label>Viewport <select id="width"><option value="1440">1440 ×900 desktop</option><option value="1280">1280 ×800 desktop</option><option value="390">390px phone</option><option value="320">320px phone</option></select></label><div class="pair"><div><h3>A · accepted landscape plate placement</h3><img data-prefix="final-browser/A-" src="final-browser/A-1440.png" alt="Actual Wagtail layout A"><details><summary>Complete opening A</summary><img data-prefix="final-browser/A-opening-" src="final-browser/A-opening-1440.png" alt="Full opening A"></details></div><div><h3>B · recommended immediate balance</h3><img data-prefix="final-browser/B-" src="final-browser/B-1440.png" alt="Actual Wagtail layout B"><details><summary>Complete opening B</summary><img data-prefix="final-browser/B-opening-" src="final-browser/B-opening-1440.png" alt="Full opening B"></details></div></div><p>B shows the full object and reading link in the first desktop viewport. Both phone alternatives retain Title → Introduction → Author → Read article → Artwork. No text overlay, clinical-content rewrite, new animation/library or mandatory interaction.</p></section><section><h2>Focused measurements</h2><table><tr><th>Scenario</th><th>Performance</th><th>Accessibility</th><th>LCP ms</th><th>CLS</th><th>Image bytes</th></tr>'
    for r in performance:page+='<tr>'+''.join(f'<td>{html.escape(str(v))}</td>'for v in[r['scenario'],r['performance'],r['accessibility'],round(r['lcp_ms']),round(r['cls'],5),r['image_transfer_bytes']])+'</tr>'
    page+='</table><p>New E2 and altered layout only. Cold comparable runs; raw reports/traces and selected rendition retained. E1’s previously accepted engineering is not re-audited.</p><p><a href="final-browser/comparison-browser.json">Browser source-selection, accessibility, keyboard, short-screen touch, reduced-motion and no-JavaScript evidence</a> · <a href="focused-source.json">One-article parity, native hashes, E1 preservation and private gates</a>.</p></section><p>No further generation. No push, merge, Render, staging, deployment or production CMS mutation. Native toolbar zoom and physical handsets remain UNVERIFIED. Stop for final owner creative selection.</p></main><script>document.querySelector("#width").addEventListener("change",e=>document.querySelectorAll("[data-prefix]").forEach(i=>i.src=i.dataset.prefix+e.target.value+".png"))</script></html>'
    (OUT/'review.html').write_text(page,encoding='utf-8')
    package=OUT.parent/f'Aastha-Cystic-E1-E2-{sha[:7]}-comparison.zip';assert not package.exists();manifest={}
    files=[p for name in ['artwork','documents','final-browser','performance']for p in(OUT/name).rglob('*')if p.is_file()]
    files += [OUT/n for n in ['review.html','source.patch','verification.json','focused-source.json','focused-source.log','focused-unit.log']]
    with zipfile.ZipFile(package,'w',zipfile.ZIP_DEFLATED)as z:
        for file in files:
            if file.suffix in{'.db','.sqlite3','.webm'}:continue
            name=file.relative_to(OUT).as_posix();data=file.read_bytes();z.writestr(name,data);manifest[name]=hashlib.sha256(data).hexdigest()
        for name in git('diff','--name-only',BASE,'HEAD').decode().splitlines():
            data=(ROOT/name).read_bytes();z.writestr('source/'+name,data);manifest['source/'+name]=hashlib.sha256(data).hexdigest()
        z.writestr('README.txt',f'PRIVATE CYSTIC ACNE FINAL COMPARISON / {sha}\nOpen review.html. E1 and E2 masters/renditions, exact provenance, equal creative assessment, real A/B Wagtail pages, focused measurements and source patch.\nCompact comparison only: apply source.patch to accepted 58dd132 local source, preserve the E1 fixture, and put artwork/ at audit-artifacts/cystic-final-comparison-2026-11-17/artwork for private preview settings. No database, new library or production changes.\nRecommendation E2/B remains subject to final owner selection, medical context and commercial rights.\n')
        z.writestr('payload-manifest.json',json.dumps({'sourceSha':sha,'files':manifest},indent=2))
    with zipfile.ZipFile(package)as z:assert z.testzip()is None
    Path(str(package)+'.sha256').write_text(hashlib.sha256(package.read_bytes()).hexdigest()+'  '+package.name+'\n',encoding='utf-8');print(package)


if __name__=='__main__':main()
