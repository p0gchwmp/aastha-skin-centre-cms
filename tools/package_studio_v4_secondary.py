"""Private offline review and exact source patch; no database/media export."""
from pathlib import Path
import json,hashlib,subprocess,shutil,zipfile,gzip,html
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'audit-artifacts/secondary-pages-2026-11-17';BASE='c628259eb9c7b44cfaa11402c87a158fc1ad47fd'
def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,d):p.write_text(json.dumps(d,indent=2),encoding='utf-8')
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 sha=git('rev-parse','HEAD').decode().strip();assert not git('diff','--name-only').strip()
 browser=read(OUT/'checkpoint-browser/browser-report.json');source=read(OUT/'source-review.json');captures=read(OUT/'checkpoint-captures/capture-run.json')
 for r in (browser,source,captures):assert r['sourceSha']==sha
 assert not source['trackedDirty'] and source['releaseRoutes']==77 and source['protectedRenderedMain']=='EXACT PARITY'
 assert len(browser['layouts'])==24 and len(browser['enlargedText'])==6 and not browser['errors'] and not browser['failedNetwork']
 assert len(captures['layouts'])==40
 folder=OUT/('review-'+sha[:12]);assert not folder.exists();folder.mkdir();(folder/'evidence').mkdir()
 for name,target in [('before','before'),('checkpoint-captures','final-captures'),('performance-before','performance-before'),('performance-final','performance-after')]:shutil.copytree(OUT/name,folder/'evidence'/target)
 shutil.copytree(ROOT/'docs/secondary-pages',folder/'documents');shutil.copytree(OUT/'checkpoint-browser',folder/'evidence/browser',ignore=shutil.ignore_patterns('video-raw','*.webm'))
 for name in ('source-review.json','baseline-source.json','django-final.log','source-final.log','browser-final.log','performance-final.log','initial-git-status.txt'):shutil.copy2(OUT/name,folder/'evidence'/name)
 failures=[]
 for p in OUT.glob('*working*.log'):
  text=p.read_text(encoding='utf-8-sig',errors='replace')
  if any(s in text for s in ('AssertionError','FAILED','Timeout','Traceback')):failures.append({'file':p.name,'tail':text[-3000:]})
 write(folder/'evidence/working-failures.json',failures)
 perf=[]
 for phase in ('before','after'):
  meta=read(OUT/('performance-before'if phase=='before'else'performance-final')/'run.json');assert meta['sourceSha']==(BASE if phase=='before' else sha) and not meta['trackedDirty']
  for name in ('contact','locations','search','missing'):
   for run in (1,2):
    r=read(OUT/('performance-before'if phase=='before'else'performance-final')/f'{name}-mobile-{run}.json');error=r.get('runtimeError');row={'phase':phase,'page':name,'run':run,'runtimeError':error}
    if error:
     assert name=='missing' and error['code']=='ERRORED_DOCUMENT_REQUEST';row['status']='UNAVAILABLE: Lighthouse refuses actual HTTP404; raw error retained'
    else:
     a=r['audits'];net=a['network-requests']['details']['items'];row.update(status='COMPLETE',performance=r['categories']['performance']['score']*100,accessibility=r['categories']['accessibility']['score']*100,lcpMs=a['largest-contentful-paint']['numericValue'],cls=a['cumulative-layout-shift']['numericValue'],lcpEvidence=a.get('largest-contentful-paint-element',{}).get('details'),transferBytes=sum(n.get('transferSize',0)for n in net),scriptBytes=sum(n.get('transferSize',0)for n in net if n.get('resourceType')=='Script'),cssBytes=sum(n.get('transferSize',0)for n in net if n.get('resourceType')=='Stylesheet'),imageBytes=sum(n.get('transferSize',0)for n in net if n.get('resourceType')=='Image'),failedRequests=[n for n in net if n.get('statusCode',200)>=400])
     assert not row['failedRequests']
     if phase=='after':assert row['lcpMs']<=2500 and row['cls']<.1 and row['accessibility']==100,row
    perf.append(row)
 write(folder/'performance-comparison.json',perf)
 intermediate=read(OUT/'performance-after/locations-mobile-1.json')
 write(folder/'evidence/pre-correction-lighthouse-findings.json',{'sourceSha':read(OUT/'performance-after/run.json')['sourceSha'],'status':'INTERMEDIATE; corrected before final checkpoint','findings':{k:intermediate['audits'][k]for k in ['heading-order','label-content-name-mismatch']}})
 assert len(browser['recoveryPerformance'])==2
 for r in browser['recoveryPerformance']:assert r['phase']=='after' and r['status']==404 and r['lcp']['time']<=2500 and r['cls']<.1
 write(folder/'actual-404-performance.json',browser['recoveryPerformance'])
 (folder/'recordings').mkdir();videos=[]
 for name in ('desktop-secondary-journey','mobile-secondary-journey'):
  original=OUT/f'checkpoint-browser/{name}.webm';assert original.stat().st_size>0;target=folder/f'recordings/{name}.mp4'
  subprocess.run(['ffmpeg','-v','error','-i',str(original),'-c:v','libx264','-crf','24','-pix_fmt','yuv420p','-movflags','+faststart','-an',str(target)],check=True)
  probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',str(target)]));assert float(probe['format']['duration'])>5 and int(probe['streams'][0]['nb_read_frames'])>100
  subprocess.run(['ffmpeg','-v','error','-i',str(target),'-f','null','-'],check=True);videos.append({'path':str(target.relative_to(folder)).replace('\\','/'),'sha256':digest(target),'probe':probe})
 write(folder/'recordings/verification.json',videos)
 (folder/'source.patch').write_bytes(git('diff','--binary',BASE,sha));changed=git('diff','--name-only',BASE,sha).decode().splitlines()
 for name in changed:
  p=ROOT/name
  if p.is_file():target=folder/'source'/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,target)
 shutil.copytree(ROOT/'home/static/ui',folder/'compiled-ui')
 before=ROOT/'audit-artifacts/reading-room-2026-11-17/review-c628259eb9c7/compiled-ui/studio-v3.js';after=ROOT/'home/static/ui/studio-v3.js';css=ROOT/'home/static/css/studio-v4-secondary.css'
 write(folder/'bundle-effect.json',{'newDependencies':0,'newArtwork':0,'sharedV3Entry':{phase:{'bytes':p.stat().st_size,'gzipBytes':len(gzip.compress(p.read_bytes(),mtime=0))}for phase,p in [('before',before),('after',after)]},'conditionalSecondaryCss':{'bytes':css.stat().st_size,'gzipBytes':len(gzip.compress(css.read_bytes(),mtime=0))},'note':'CSS only for secondary/recovery families; homepage, journal, booking and treatment pages do not request it. No new JS module/library.'})
 write(folder/'checkpoint.json',{'sourceSha':sha,'baseline':BASE,'branch':git('branch','--show-current').decode().strip(),'ownerCreativeApproval':'PENDING','clinicHours':'UNCHANGED; reception reconciliation pending','clinicalRightsPublication':'UNCHANGED; no new approval','sourceFiles':changed,'nativeZoom':'UNVERIFIED','physicalDevices':'UNVERIFIED','screenReader':'UNVERIFIED','deployment':'NONE'})
 rows=''.join(f"<tr><td>{r['phase']}</td><td>{r['page']} {r['run']}</td><td>{r.get('performance','—')}</td><td>{str(round(r['lcpMs']/1000,2))+'s'if 'lcpMs'in r else '404 unavailable'}</td><td>{r.get('cls','—')}</td></tr>"for r in perf)
 board='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Aastha secondary pages — private review</title><style>*{box-sizing:border-box}body{margin:0;background:#f7f5ed;color:#173d36;font:16px/1.6 system-ui}main{max-width:1400px;margin:auto;padding:24px}h1{font-size:clamp(32px,5vw,60px);line-height:1.1}a{color:inherit}select{font:inherit;min-height:44px;margin:6px;padding:6px}figure{margin:0;min-width:0}img,video{max-width:100%;height:auto}img{display:block;border:1px solid #b7c6bb}.comparison{display:grid;grid-template-columns:1fr 1fr;gap:20px}video{width:100%}td,th{text-align:left;padding:8px;border-bottom:1px solid #b7c6bb}.table{overflow:auto}table{width:100%;font-size:14px}code{overflow-wrap:anywhere}@media(max-width:600px){main{padding:16px}.comparison{grid-template-columns:1fr}}</style><main><p>Private development / owner creative review pending</p><h1>Reception, wayfinding and recovery</h1><p>Three targeted improvements: a clear reception hierarchy and real branch jumps; earlier mobile branch addresses with native focus/history; and a coherent search index with useful edit/clear recovery. About, physician, individual branches and accepted experiences are preserved.</p><p>Source <code>SHA</code></p><p><a href="documents/HANDOFF.md">Three corrections, scope and owner decisions</a> · <a href="documents/INDEPENDENT_CRITIQUE.md">Independent critique</a> · <a href="source.patch">Exact source patch</a> · <a href="evidence/source-review.json">77-route parity</a> · <a href="evidence/browser/browser-report.json">Browser/accessibility</a> · <a href="bundle-effect.json">Bundle effect</a></p><label>Viewport<select id="width"><option>1440</option><option>768</option><option>390</option><option>320</option></select></label><label>Actual page<select id="scene"><option value="contact">Contact</option><option value="locations">Locations overview</option><option value="search">Search entry</option><option value="empty">Empty search</option><option value="results">Real search results</option><option value="missing">404 recovery</option><option value="about">Preserved About</option><option value="doctor">Preserved physician</option><option value="karan">Preserved Karan Nagar</option><option value="paloura">Preserved Paloura</option></select></label><div class="comparison"><figure><figcaption>Before — accepted checkpoint</figcaption><img id="before" alt="Actual baseline page"></figure><figure><figcaption>After — secondary experience</figcaption><img id="after" alt="Actual implemented page"></figure></div><h2>Complete interaction recordings</h2><div class="comparison"><figure><figcaption>Desktop reception, branch comparison and search</figcaption><video controls preload="metadata" src="recordings/desktop-secondary-journey.mp4"></video></figure><figure><figcaption>Emulated mobile touch, branch focus and recovery</figcaption><video controls preload="metadata" src="recordings/mobile-secondary-journey.mp4"></video></figure></div><h2>Cold mobile performance</h2><div class="table"><table><thead><tr><th>Phase</th><th>Page/run</th><th>Performance</th><th>LCP</th><th>CLS</th></tr></thead><tbody>ROWS</tbody></table></div><p>Lighthouse refuses actual404 documents. Failed traces are retained, with no invented score. <a href="actual-404-performance.json">Actual404 browser LCP/CLS</a> uses cold150ms latency/1.6Mbps download/4×CPU; this is separate from Lighthouse simulation. Final healthy Lighthouse runs must meet LCP≤2.5s, CLS&lt;0.1 and accessibility100.</p><p>Twenty-four accessibility/layout states, six larger-text cases and short-screen journeys are separate evidence. Native toolbar zoom, physical handsets and actual screen-reader sessions remain unverified. Clinic schedules and all clinical/media holds are unchanged. No publication or deployment approval.</p><script>const w=document.getElementById('width'),s=document.getElementById('scene');function show(){for(const phase of ['before','after'])document.getElementById(phase).src='evidence/'+(phase==='before'?'before':'final-captures')+'/'+s.value+'-'+w.value+'.png'}w.onchange=s.onchange=show;show();</script></main></html>'''.replace('SHA',html.escape(sha)).replace('ROWS',rows)
 (folder/'review.html').write_text(board,encoding='utf-8');(folder/'README.txt').write_text('Open review.html offline. Private owner review only. Apply source.patch to '+BASE+' for exact tracked source reconstruction. Live CMS replay requires existing sanitized local fixture/dependencies; no database, credentials or private artwork masters included. See documents/HANDOFF.md.\n',encoding='utf-8')
 write(folder/'manifest.json',{str(p.relative_to(folder)).replace('\\','/'):digest(p)for p in folder.rglob('*')if p.is_file()})
 archive=OUT/f'Aastha-Secondary-Pages-{sha[:12]}.zip'
 with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for p in folder.rglob('*'):
   if p.is_file():z.write(p,p.relative_to(folder))
 with zipfile.ZipFile(archive)as z:assert z.testzip()is None
 result={'sourceSha':sha,'folder':str(folder),'zip':str(archive),'zipBytes':archive.stat().st_size,'zipSha256':digest(archive)};write(OUT/'package-result.json',result);print(json.dumps(result,indent=2))
if __name__=='__main__':main()
