"""Create a SHA-bound, offline review without exporting CMS databases or private media."""
from pathlib import Path
import gzip, hashlib, html, json, shutil, subprocess, zipfile

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'audit-artifacts/reading-room-2026-11-17'
BASE='81ad24b4db95d160a0bfc5d7425149b375e62c6e'

def run(*args):return subprocess.check_output(args,cwd=ROOT)
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,data):p.write_text(json.dumps(data,indent=2),encoding='utf-8')
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    sha=run('git','rev-parse','HEAD').decode().strip()
    assert not run('git','diff','--name-only').strip(),'Tracked source is dirty'
    source=read(OUT/'source-review.json');browser=read(OUT/'final-browser/browser-report.json')
    captures=read(OUT/'final-captures/capture-run.json')
    for report in (source,browser,captures):assert report['sourceSha']==sha
    assert source['trackedDirty'] is False and source['releaseRoutes']==77
    assert len(browser['layouts'])==4 and len(browser['articles'])==10
    assert not browser['errors'] and not browser['failedNetwork']
    folder=OUT/('review-'+sha[:12]);assert not folder.exists(),'Keep historical packages'
    folder.mkdir();(folder/'evidence').mkdir()
    for name in ('before','final-captures','performance-before','performance-after'):
        shutil.copytree(OUT/name,folder/'evidence'/name)
    shutil.copytree(ROOT/'docs/reading-room',folder/'documents')
    shutil.copytree(OUT/'final-browser',folder/'evidence/browser',ignore=shutil.ignore_patterns('video-raw','*.webm'))
    for name in ('source-review.json','baseline-source.json','unit-final.log','source-final.log','browser-final.log','performance-after.log'):
        shutil.copy2(OUT/name,folder/'evidence'/name)
    failures={}
    for p in sorted(OUT.glob('browser-working*/browser-report.json')):
        r=read(p);failures[str(p.parent.name)]={'layoutsCompleted':len(r.get('layouts',[])),'journeys':r.get('journeys',[]),'errors':r.get('errors',[])}
    write(folder/'evidence/working-history.json',failures)
    comparison=[]
    for phase in ('before','after'):
        meta=read(OUT/f'performance-{phase}/run.json')
        assert meta['sourceSha']==(BASE if phase=='before' else sha) and not meta['trackedDirty']
        for key in ('mobile-1','mobile-2','desktop-1'):
            r=read(OUT/f'performance-{phase}/{key}.json');assert not r.get('runtimeError'),r.get('runtimeError')
            a=r['audits'];net=a['network-requests']['details']['items']
            lcp=a.get('largest-contentful-paint-element',{}).get('details')
            if not lcp:lcp=a.get('lcp-breakdown-insight',{}).get('details')
            row={'phase':phase,'run':key,'performance':r['categories']['performance']['score']*100,'accessibility':r['categories']['accessibility']['score']*100,'lcpMs':a['largest-contentful-paint']['numericValue'],'cls':a['cumulative-layout-shift']['numericValue'],'transferBytes':sum(x.get('transferSize',0)for x in net),'imageTransferBytes':sum(x.get('transferSize',0)for x in net if x.get('resourceType')=='Image'),'scriptTransferBytes':sum(x.get('transferSize',0)for x in net if x.get('resourceType')=='Script'),'cssTransferBytes':sum(x.get('transferSize',0)for x in net if x.get('resourceType')=='Stylesheet'),'lcpEvidence':lcp,'failedRequests':[x for x in net if x.get('statusCode',200)>=400]}
            assert not row['failedRequests']
            if phase=='after':assert row['lcpMs']<=2500 and row['cls']<.1 and row['accessibility']==100,row
            comparison.append(row)
    write(folder/'performance-comparison.json',comparison)
    videos=[];(folder/'recordings').mkdir()
    for name in ('desktop-reading-navigation','mobile-reading-navigation'):
        original=OUT/f'final-browser/{name}.webm';assert original.stat().st_size>0
        target=folder/f'recordings/{name}.mp4'
        subprocess.run(['ffmpeg','-v','error','-i',str(original),'-c:v','libx264','-crf','24','-pix_fmt','yuv420p','-movflags','+faststart','-an',str(target)],check=True)
        probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',str(target)]))
        assert float(probe['format']['duration'])>5 and int(probe['streams'][0]['nb_read_frames'])>100
        subprocess.run(['ffmpeg','-v','error','-i',str(target),'-f','null','-'],check=True)
        videos.append({'path':str(target.relative_to(folder)).replace('\\','/'),'sha256':digest(target),'probe':probe})
    write(folder/'recordings/verification.json',videos)
    patch=run('git','diff','--binary',BASE,sha);(folder/'source.patch').write_bytes(patch)
    changed=run('git','diff','--name-only',BASE,sha).decode().splitlines()
    for name in changed:
        p=ROOT/name
        if p.is_file():target=folder/'source'/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,target)
    shutil.copytree(ROOT/'home/static/ui',folder/'compiled-ui')
    sizes=[{'path':str(p.relative_to(ROOT/'home/static/ui')).replace('\\','/'),'bytes':p.stat().st_size,'gzipBytes':len(gzip.compress(p.read_bytes(),mtime=0))}for p in (ROOT/'home/static/ui').rglob('*')if p.is_file()]
    write(folder/'bundle-sizes.json',sizes)
    write(folder/'checkpoint.json',{'sourceSha':sha,'baseline':BASE,'branch':run('git','branch','--show-current').decode().strip(),'sourceFiles':changed,'newDependencies':0,'ownerCreativeApproval':'PENDING','clinicalRightsPublication':'UNCHANGED; no new approval','nativeZoom':'UNVERIFIED','physicalHandset':'UNVERIFIED; emulated touch only','actualScreenReader':'UNVERIFIED','deployment':'NONE'})
    rows=''.join(f"<tr><td>{r['phase']}</td><td>{r['run']}</td><td>{r['performance']:.0f}</td><td>{r['lcpMs']/1000:.2f}s</td><td>{r['cls']:.5f}</td><td>{r['imageTransferBytes']/1024:.1f} KiB</td></tr>"for r in comparison)
    board='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Aastha Reading Room — private review</title><style>*{box-sizing:border-box}body{margin:0;background:#f7f5ed;color:#173d36;font:16px/1.6 system-ui}main{max-width:1400px;margin:auto;padding:24px}h1{font-size:clamp(32px,5vw,64px);line-height:1.1}a{color:inherit}button,select{min-height:44px;font:inherit;margin:4px;padding:6px 12px}figure{margin:0;min-width:0}img,video{max-width:100%;height:auto}img{display:block;border:1px solid #b7c6bb}.comparison{display:grid;grid-template-columns:1fr 1fr;gap:20px}video{width:100%}td,th{text-align:left;padding:8px;border-bottom:1px solid #b7c6bb}table{font-size:14px;width:100%}.table{overflow:auto}code{overflow-wrap:anywhere}@media(max-width:600px){.comparison{grid-template-columns:1fr}main{padding:16px}}</style><main><p>Private development / owner creative review pending</p><h1>The Aastha Reading Room</h1><p>Actual published headings, a focused reading column and a new asymmetric continuation spread. The existing native menu now includes search and direct clinic entries. Clinical copy and accepted artwork presentations are preserved.</p><p>Source: <code>SHA</code></p><p><a href="documents/HANDOFF.md">Handoff and limitations</a> · <a href="documents/INDEPENDENT_CRITIQUE.md">Independent critique</a> · <a href="documents/DEPENDENCIES.md">Dependencies</a> · <a href="source.patch">Exact patch</a> · <a href="evidence/source-review.json">77-route parity</a> · <a href="evidence/browser/browser-report.json">Browser/AA report</a></p><label>Viewport <select id="width"><option>1440</option><option>768</option><option>390</option><option>320</option></select></label><label>Composition <select id="scene"><option value="opening">Opening</option><option value="reading">Reading column</option><option value="related">Related reading</option><option value="menu">Navigation</option><option value="cover">Preserved cover</option></select></label><div class="comparison"><figure><figcaption>Before — accepted baseline</figcaption><img id="before" alt="Actual baseline page composition"></figure><figure><figcaption>After — Reading Room</figcaption><img id="after" alt="Actual implemented page composition"></figure></div><h2>Actual interaction recordings</h2><div class="comparison"><figure><figcaption>Desktop mouse, chapter movement and navigation</figcaption><video controls preload="metadata" src="recordings/desktop-reading-navigation.mp4"></video></figure><figure><figcaption>Emulated mobile touch journey</figcaption><video controls preload="metadata" src="recordings/mobile-reading-navigation.mp4"></video></figure></div><h2>Comparable cold Lighthouse runs</h2><div class="table"><table><thead><tr><th>Phase</th><th>Run</th><th>Performance</th><th>LCP</th><th>CLS</th><th>Image transfer</th></tr></thead><tbody>ROWS</tbody></table></div><p>Each after run must meet LCP ≤2.5s, CLS &lt;0.1 and Lighthouse accessibility 100. See raw reports and traces, not only scores. Twelve focused axe scan states and keyboard/no-JavaScript journeys are separate evidence.</p><p>Native browser zoom, physical handsets and actual screen-reader sessions remain unverified. No owner, clinical, rights or publication approval is implied. No new artwork, deployment or production CMS changes.</p><script>const w=document.getElementById('width'),s=document.getElementById('scene');function show(){for(const phase of ['before','after'])document.getElementById(phase).src='evidence/'+(phase==='before'?'before':'final-captures')+'/'+s.value+'-'+w.value+'.png'}w.onchange=s.onchange=show;show();</script></main></html>'''.replace('SHA',html.escape(sha)).replace('ROWS',rows)
    (folder/'review.html').write_text(board,encoding='utf-8')
    (folder/'README.txt').write_text('Open review.html offline. This is a private source/evidence review, not a deployable public release.\nApply source.patch to '+BASE+' to reconstruct the exact tracked source tree. Use the existing sanitized local fixture and installed dependencies for live CMS replay; no database, secrets or unrelated private artwork masters are exported. See documents/HANDOFF.md.\n',encoding='utf-8')
    files={str(p.relative_to(folder)).replace('\\','/'):digest(p)for p in folder.rglob('*')if p.is_file()};write(folder/'manifest.json',files)
    archive=OUT/f'Aastha-Reading-Room-{sha[:12]}.zip'
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
        for p in folder.rglob('*'):
            if p.is_file():z.write(p,p.relative_to(folder))
    with zipfile.ZipFile(archive)as z:assert z.testzip()is None
    write(OUT/'package-result.json',{'sourceSha':sha,'folder':str(folder),'zip':str(archive),'zipBytes':archive.stat().st_size,'zipSha256':digest(archive),'files':len(files)})
    print(json.dumps(read(OUT/'package-result.json'),indent=2))

if __name__=='__main__':main()
