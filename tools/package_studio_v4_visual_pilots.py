"""Portable private source/artwork/evidence package, excluding data and clinical-result media."""
from pathlib import Path
import csv,hashlib,io,json,shutil,subprocess,zipfile
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'audit-artifacts/premium-visual-pilots';BASE='b880f3b25ced00f6afdb6b2341e7aa2fe20fde8a'
FILMS={'desktop-artwork':'Desktop: scroll reveal, category framing, detail inspection and article','mobile-artwork':'Touch: native panorama, discovery selection and illustration','keyboard-artwork':'Keyboard: panorama, native categories and detail control','reduced-motion':'Reduced motion: instant useful states without choreography','no-javascript':'No JavaScript: full artwork and published destinations'}
PILOTS={'home':'A · The Loom of Light','treatments':'B · A Field of Possibilities — treatments','conditions':'B · A Field of Possibilities — concerns','whiteheads':'C · Educational illustration — clinical hold'}
def git(*args):return subprocess.check_output(['git','-C',str(ROOT),*args])
def main():
 sha=git('rev-parse','HEAD').decode().strip()
 assert sha!=BASE and not git('diff','HEAD','--name-only').strip(),'Commit source before packaging.'
 verification=json.loads((OUT/'verification.json').read_text(encoding='utf-8'));assert verification['sourceSha']==sha
 (OUT/'source.patch').write_bytes(git('diff','--binary',BASE,'HEAD'));(OUT/'changed-files.txt').write_bytes(git('diff','--stat',BASE,'HEAD'))
 shutil.copytree(ROOT/'docs/premium-visual-pilots',OUT/'documents',dirs_exist_ok=True)
 recordings={}
 for key in FILMS:
  source=OUT/f'{key}.webm';assert source.stat().st_size>10000
  target=OUT/f'{key}.mp4'
  subprocess.run(['ffmpeg','-y','-i',str(source),'-c:v','libx264','-preset','fast','-crf','21','-pix_fmt','yuv420p','-movflags','+faststart',str(target)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
  probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration,size:stream=codec_name,nb_frames,width,height','-of','json',str(target)]));assert float(probe['format']['duration'])>3 and int(probe['streams'][0]['nb_frames'])>60
  subprocess.run(['ffmpeg','-v','error','-i',str(target),'-f','null','-'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);recordings[key]=probe
 (OUT/'recording-verification.json').write_text(json.dumps(recordings,indent=2),encoding='utf-8')
 performances=[]
 for file in sorted((OUT/'lighthouse').glob('*.json')):
  j=json.loads(file.read_text(encoding='utf-8'));assert not j.get('runtimeError'),file.name
  a=j['audits'];performances.append([file.stem,round(j['categories']['performance']['score']*100),round(a['largest-contentful-paint']['numericValue']),round(a['cumulative-layout-shift']['numericValue'],5),round(a['total-byte-weight']['numericValue'])])
 with (OUT/'performance.csv').open('w',newline='',encoding='utf-8-sig')as f:
  w=csv.writer(f);w.writerow(['Scenario','Performance','LCP ms','CLS','Total bytes']);w.writerows(performances)
 styles='*{box-sizing:border-box}body{margin:0;background:#f7f6f0;color:#183d36;font:16px/1.6 system-ui}main{max-width:1480px;margin:auto;padding:28px}h1{font-size:clamp(2.2rem,5vw,5rem);line-height:1.06;max-width:20ch}h2{font-size:2rem}a{color:inherit}img,video{display:block;width:100%;height:auto}figure{margin:0}figcaption{padding:12px 0}section{margin-block:48px}.pair{display:grid;grid-template-columns:1fr 1fr;gap:24px}.originals{display:grid;grid-template-columns:repeat(3,1fr);gap:24px}select{padding:10px;font:inherit}td,th{text-align:left;padding:9px;border-bottom:1px solid #b7c8be}table{display:block;overflow:auto}video.portrait{max-width:390px}:focus-visible{outline:3px solid #712b44;outline-offset:4px}@media(max-width:750px){main{padding:18px}.pair,.originals{grid-template-columns:1fr}}'
 html=f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><meta name="robots" content="noindex,nofollow"><title>Three visual pilots — private review</title><style>{styles}</style><main><p>Aastha / private Creative Director review / 16 November 2026</p><h1>Material, print and medical illustration.</h1><p>Three original candidates inside current Wagtail pages. Checkpoint <code>{sha}</code>. Accepted Atlas and Folio are preserved. All artwork awaits approval; C has a separate clinical hold.</p><p><a href="documents/IMPLEMENTATION.md">Visual gaps and source changes</a> · <a href="documents/RIGHTS_AND_CLINICAL_LEDGER.md">Rights and clinical ledger</a> · <a href="documents/INDEPENDENT_REVIEW.md">Independent critique</a> · <a href="artwork/provenance.json">Exact generation prompts / provenance</a> · <a href="source.patch">Exact Git patch</a> · <a href="verification.json">Final verification</a></p><section><h2>Three originals</h2><div class="originals">'
 for key,name in [('A-loom-of-light.png','A · The Loom of Light'),('B-field-of-possibilities.png','B · A Field of Possibilities'),('C-closed-comedone.png','C · Clinical review hold')]:html+=f'<figure><a href="artwork/originals/{key}"><img src="artwork/originals/{key}" alt="{name}"></a><figcaption>{name}</figcaption></figure>'
 html+='</div><p>Text-only original generation. No owner reference image or third-party art input. All originals and responsive WebP files are included, with hashes. Illustration C is unverified anatomy, not a clinical photograph or approved teaching diagram.</p></section><section><h2>Actual motion</h2><div class="pair">'
 for key,label in FILMS.items():html+=f'<figure><figcaption>{label}</figcaption><video controls preload="metadata" src="{key}.mp4"'+(' class="portrait"'if key in ['mobile-artwork','keyboard-artwork','no-javascript']else'')+'></video></figure>'
 html+='</div><p>Each complete film is frame-count/duration checked and fully decoded. <a href="recording-verification.json">Recording verification</a>. Physical handset frame pacing remains outside browser emulation.</p></section><label>Viewport <select id="width"><option>1440</option><option>768</option><option>390</option><option>320</option></select></label>'
 for key,label in PILOTS.items():
  html+=f'<section><h2>{label}</h2><div class="pair"><figure><figcaption>Before · accepted source checkpoint</figcaption><img data-pilot="{key}" data-side="before" src="before/{key}-1440.png" alt="Before {label}"></figure><figure><figcaption>After · private art composition</figcaption><a data-art="{key}" href="after/{key}-1440-art.png"><img data-pilot="{key}" data-side="after" src="after/{key}-1440.png" alt="After {label}"></a></figure></div></section>'
 html+='<section><h2>Measured performance</h2><table><tr><th>Scenario</th><th>Performance</th><th>LCP ms</th><th>CLS</th><th>Bytes</th></tr>'+''.join('<tr>'+''.join(f'<td>{x}</td>'for x in row)+'</tr>'for row in performances)+'</table><p>Cold local Lighthouse navigations; emulated mobile and desktop. Private review is intentionally noindex. Before and after source use separate local servers.</p></section>'
 html+='<section><h2>Evidence and outstanding decisions</h2><p><a href="browser-report.json">Responsive, input, motion, lifecycle, privacy, console and request report</a> · <a href="source-and-bundle-audit.json">96-route content/SEO/component parity and bundle effect</a> · <a href="atlas-regression/browser-report.json">Atlas regression</a> · <a href="folio-regression/browser-report.json">Folio regression</a></p><p>Independent review prompted reduced H06 spacing, visible mobile pan instruction, real directory link before art, neutral tablet hierarchy and caption separation. All three candidates need owner judgment; C requires qualified anatomical/context review or corrected commissioned illustration. Existing P01/P03/P02 study, Derma Dew and clinical-result holds, nineteen local-only area routes and booking consent remain. No push, merge, Render, staging, deployment or production CMS change.</p></section></main><script>document.querySelector("#width").addEventListener("change",e=>{document.querySelectorAll("[data-pilot]").forEach(i=>i.src=i.dataset.side+"/"+i.dataset.pilot+"-"+e.target.value+".png");document.querySelectorAll("[data-art]").forEach(a=>a.href="after/"+a.dataset.art+"-"+e.target.value+"-art.png")})</script></html>'
 (OUT/'review.html').write_text(html,encoding='utf-8')
 archive=zipfile.ZipFile(io.BytesIO(git('archive','--format=zip','HEAD')));package=OUT.parent/f'Aastha-Premium-Visual-Pilots-{sha[:7]}-portable.zip';excluded=[]
 with zipfile.ZipFile(package,'w',zipfile.ZIP_DEFLATED,compresslevel=6)as target:
  for item in archive.infolist():
   name=item.filename;p=Path(name)
   if item.is_dir():continue
   if '/clinical-results/'in name or name.startswith('media/')or p.suffix in {'.sqlite3','.db','.sql','.dump','.pem','.key'}or(p.name.startswith('.env')and p.name!='.env.example'):excluded.append(name);continue
   target.writestr('source/'+name,archive.read(item))
  for folder in [OUT,ROOT/'audit-artifacts/completion-batch-5/artwork',ROOT/'home/static/ui']:
   for file in folder.rglob('*'):
    if file.is_file()and 'raw-video'not in file.parts and not file.name.startswith(('critic-','diagnostic-'))and not file.name.endswith('-draft.png')and file.suffix!='.webm':target.write(file,'source/'+file.relative_to(ROOT).as_posix())
  for file in (ROOT/'home/static/css').glob('*-bundle.css'):target.write(file,'source/'+file.relative_to(ROOT).as_posix())
  target.writestr('README.txt',f'PRIVATE REVIEW / {sha}\nOpen source/audit-artifacts/premium-visual-pilots/review.html for the three originals, actual Wagtail compositions, complete playable films and four-width comparisons.\nRUN_LOCAL.ps1 reconstructs a fresh isolated fixture. Source, exact patch, artwork provenance, originals/renditions, dependency art and prebuilt UI are included.\nNo patient-result binaries, database or secrets included. Existing rights/clinical holds continue. No public-use approval or deployment.\n')
  target.writestr('excluded-clinical-media-and-data.txt','\n'.join(excluded))
 with zipfile.ZipFile(package)as target:assert target.testzip()is None
 Path(str(package)+'.sha256').write_text(hashlib.sha256(package.read_bytes()).hexdigest()+'  '+package.name+'\n',encoding='utf-8');print(package)
if __name__=='__main__':main()
