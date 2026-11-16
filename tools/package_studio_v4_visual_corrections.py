"""Data-free portable review for targeted visual corrections; preserves the parent review."""
from pathlib import Path
import csv,hashlib,html,io,json,shutil,subprocess,zipfile
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'audit-artifacts/premium-visual-corrections'
BASE='458c9c65c4e820068ea9c926eda43d607776141a'
FILMS={'before-home-scroll':'Before / original subtle panorama movement','home-scroll':'After / horizontal panorama and separate guide controls','directory-mouse':'All treatment categories, hover intent and real guide navigation','mobile-touch':'Native touch panorama, all categories and full illustration','keyboard':'Native keyboard category selection and full-image dialog','reduced-motion':'Static artwork states without the motion engine','no-javascript':'Complete source reading and native access without JavaScript'}
PAGES={'home':'A · panorama and guide index','treatments':'B · treatment collection','conditions':'Patient Concerns · source index','whiteheads':'C · clinical hold and full-image inspection'}
def git(*args):return subprocess.check_output(['git','-C',str(ROOT),*args])
def main():
 sha=git('rev-parse','HEAD').decode().strip()
 assert sha!=BASE and not git('diff','HEAD','--name-only').strip()
 report=json.loads((OUT/'verification.json').read_text(encoding='utf-8'));assert report['sourceSha']==sha
 (OUT/'source.patch').write_bytes(git('diff','--binary',BASE,'HEAD'));(OUT/'changed-files.txt').write_bytes(git('diff','--stat',BASE,'HEAD'))
 shutil.copytree(ROOT/'docs/premium-visual-corrections',OUT/'documents',dirs_exist_ok=True)
 recordings={}
 for key in FILMS:
  source=OUT/f'{key}.webm';assert source.stat().st_size>10000,key
  target=OUT/f'{key}.mp4'
  subprocess.run(['ffmpeg','-y','-i',str(source),'-c:v','libx264','-preset','fast','-crf','21','-pix_fmt','yuv420p','-movflags','+faststart',str(target)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
  probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration,size:stream=codec_name,nb_frames,width,height','-of','json',str(target)]))
  assert float(probe['format']['duration'])>3 and int(probe['streams'][0]['nb_frames'])>60,key
  subprocess.run(['ffmpeg','-v','error','-i',str(target),'-f','null','-'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);recordings[key]=probe
 (OUT/'recording-verification.json').write_text(json.dumps(recordings,indent=2),encoding='utf-8')
 performance=[]
 for file in sorted((OUT/'lighthouse').glob('*.json')):
  j=json.loads(file.read_text(encoding='utf-8'));assert not j.get('runtimeError'),file.name;a=j['audits']
  performance.append([file.stem,round(j['categories']['performance']['score']*100),round(a['largest-contentful-paint']['numericValue']),round(a['cumulative-layout-shift']['numericValue'],5),round(a['total-byte-weight']['numericValue'])])
 with(OUT/'performance.csv').open('w',encoding='utf-8-sig',newline='')as f:w=csv.writer(f);w.writerow(['Scenario','Performance','LCP ms','CLS','Bytes']);w.writerows(performance)
 style='*{box-sizing:border-box}body{margin:0;background:#f7f6f0;color:#183d36;font:16px/1.6 system-ui}main{max-width:1500px;margin:auto;padding:28px}h1{font-size:clamp(2.3rem,5vw,5rem);line-height:1.07;max-width:19ch}h2{font-size:2rem}a{color:inherit}img,video{display:block;width:100%;height:auto}figure{margin:0}figcaption{padding:12px 0}section{margin-block:48px}.pair{display:grid;grid-template-columns:1fr 1fr;gap:25px}.gallery{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:20px}select{font:inherit;padding:10px}table{display:block;overflow:auto}th,td{text-align:left;vertical-align:top;padding:9px;border-bottom:1px solid #b7c8be}video.phone{max-width:390px}:focus-visible{outline:3px solid #712b44;outline-offset:4px}@media(max-width:750px){main{padding:18px}.pair{grid-template-columns:1fr}.gallery{grid-template-columns:1fr 1fr}}'
 page=f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><meta name="robots" content="noindex,nofollow"><title>Aastha visual corrections — private review</title><style>{style}</style><main><p>Private Creative Director review / 16 November 2026</p><h1>The artwork stays.<br>The structure changes.</h1><p>Checkpoint <code>{sha}</code>, correcting <code>{BASE}</code>. All three parent pilots received REVISE. These are targeted corrections, with no replacement medical illustration or mass generation. Accepted Atlas/Folio, published guides and booking remain preserved.</p><p><a href="documents/IMPLEMENTATION.md">Exact corrections</a> · <a href="source.patch">Git patch</a> · <a href="documents/INDEPENDENT_REVIEW.md">Independent critique</a> · <a href="documents/RIGHTS_AND_CLINICAL_LEDGER.md">Rights and five clinical questions</a> · <a href="verification.json">Verification</a> · <a href="browser-report.json">Browser/input/console/network</a> · <a href="source-and-bundle-audit.json">Content, SEO and dependencies</a></p><section><h2>Actual before and after movement</h2><div class="pair">'
 for key,label in FILMS.items():page+=f'<figure><figcaption>{label}</figcaption><video controls preload="metadata" src="{key}.mp4"'+(' class="phone"'if key in ['mobile-touch','keyboard','no-javascript']else'')+'></video></figure>'
 page+='</div><p>All films are duration/frame-count checked and fully decoded. Mobile uses browser-emulated touch; this does not certify physical handset frame pacing.</p></section><label>Viewport <select id="width"><option>1440</option><option>768</option><option>390</option><option>320</option></select></label>'
 for key,label in PAGES.items():page+=f'<section><h2>{label}</h2><div class="pair"><figure><figcaption>Before / 458c9c6</figcaption><img data-page="{key}" data-side="before" src="before/{key}-1440.png" alt="Before {label}"></figure><figure><figcaption>After / corrected private composition</figcaption><img data-page="{key}" data-side="after" src="after/{key}-1440.png" alt="After {label}"></figure></div></section>'
 browser=json.loads((OUT/'browser-report.json').read_text(encoding='utf-8'));rows=[];seen=set()
 for row in browser['categories']:
  if row['width']!=1440 or(row['kind'],row['key'])in seen:continue
  seen.add((row['kind'],row['key']));rows.append(row)
 page+='<section><h2>Published category → visual audit</h2><p>Selection owns the artwork. Individual-guide hover/focus owns only the guide preview. Medical and minor-procedure categories intentionally share a broader theme. The combined pigmentation/laser category shows glass and pigment-paper studies together. Patient Concerns has its own portrait-led index, not this collage.</p><table><tr><th>Directory</th><th>Category</th><th>Explicit state</th><th>Source entries</th><th>Actual first guide</th></tr>'
 for row in rows:page+='<tr>'+''.join(f'<td>{html.escape(str(v))}</td>'for v in[row['kind'],row['categoryLabel'],row['expectedTheme'],row['visible'],row['firstHref']])+'</tr>'
 page+='</table><p><a href="baseline-mapping-audit.json">Original first-guide-derived failure</a> · <a href="category-to-visual-audit.json">All responsive/input mappings and stationary-pointer evidence</a></p><div class="gallery">'
 for row in rows:
  if row['kind']!='treatments':continue
  key=row['key']or'all';label=html.escape(row['categoryLabel']);page+=f'<figure><figcaption>{label} / {row["expectedTheme"]}</figcaption><a href="after/treatment-category-{key}-1440.png"><img src="after/treatment-category-{key}-1440.png" alt="Actual {label} artwork and clinical destination"></a></figure>'
 page+='</div></section><section><h2>The original art remains</h2><p><a href="../premium-visual-pilots/artwork/provenance.json">Original provenance and prompts</a> · <a href="../premium-visual-pilots/artwork/renditions.json">Original/rendition hashes</a>. All three original PNGs are included unchanged. The new category compositions also include the existing private Batch 5 study dependencies, with their existing rights holds. No new artwork was generated.</p><div class="gallery">'
 for name,label in [('A-loom-of-light.png','The Loom of Light'),('B-field-of-possibilities.png','A Field of Possibilities'),('C-closed-comedone.png','Unapproved anatomy — clinical hold')]:page+=f'<figure><a href="../premium-visual-pilots/artwork/originals/{name}"><img src="../premium-visual-pilots/artwork/originals/{name}" alt="{label}"></a><figcaption>{label}</figcaption></figure>'
 page+='</div></section><section><h2>Performance and layout shift</h2><table><tr><th>Scenario</th><th>Performance</th><th>LCP ms</th><th>CLS</th><th>Bytes</th></tr>'+''.join('<tr>'+''.join(f'<td>{v}</td>'for v in row)+'</tr>'for row in performance)+'</table><p>Cold local Lighthouse navigations measured separately from regression workloads. This private review is deliberately noindex; that warning is not a production indexing change.</p></section><section><h2>Approval boundary</h2><p>All corrected pilots await Creative Director judgment. The anatomical image remains unapproved and separately gated. Dr. Cheena Langer must approve a corrected specification before any replacement is generated. All P01/P03/P02 study, Derma Dew, clinical-result and nineteen local-area-route holds remain. No push, merge, staging, Render, deployment or production CMS change.</p></section></main><script>document.querySelector("#width").addEventListener("change",e=>document.querySelectorAll("[data-page]").forEach(i=>i.src=i.dataset.side+"/"+i.dataset.page+"-"+e.target.value+".png"))</script></html>'
 (OUT/'review.html').write_text(page,encoding='utf-8')
 archive=zipfile.ZipFile(io.BytesIO(git('archive','--format=zip','HEAD')));package=OUT.parent/f'Aastha-Visual-Corrections-{sha[:7]}-portable.zip';excluded=[]
 with zipfile.ZipFile(package,'w',zipfile.ZIP_DEFLATED,compresslevel=6)as target:
  for item in archive.infolist():
   n=item.filename;p=Path(n)
   if item.is_dir():continue
   if '/clinical-results/'in n or n.startswith('media/')or p.suffix in {'.sqlite3','.db','.sql','.dump','.pem','.key'}or(p.name.startswith('.env')and p.name!='.env.example'):excluded.append(n);continue
   target.writestr('source/'+n,archive.read(item))
  for folder in[OUT,ROOT/'audit-artifacts/premium-visual-pilots/artwork',ROOT/'audit-artifacts/completion-batch-5/artwork',ROOT/'home/static/ui']:
   for f in folder.rglob('*'):
    if f.is_file()and'raw-video'not in f.parts and not f.name.startswith(('diagnostic-','critic-'))and not f.name.endswith('-draft.png')and f.suffix!='.webm':target.write(f,'source/'+f.relative_to(ROOT).as_posix())
  for f in(ROOT/'home/static/css').glob('*-bundle.css'):target.write(f,'source/'+f.relative_to(ROOT).as_posix())
  target.writestr('README.txt',f'PRIVATE AASTHA VISUAL CORRECTIONS / {sha}\nOpen source/audit-artifacts/premium-visual-corrections/review.html.\nThis package contains source, exact patch from458c9c6, unchanged original artwork, existing private study dependencies, responsive evidence, verified playable films and clinical/rights ledger.\nRUN_LOCAL.ps1 creates a new isolated sample fixture. No database, secret or patient-result binaries are included.\nNo artwork, clinical or release approval is implied. No deployment.\n')
  target.writestr('excluded-clinical-media-and-data.txt','\n'.join(excluded))
 with zipfile.ZipFile(package)as z:assert z.testzip()is None
 Path(str(package)+'.sha256').write_text(hashlib.sha256(package.read_bytes()).hexdigest()+'  '+package.name+'\n',encoding='utf-8');print(package)
if __name__=='__main__':main()
