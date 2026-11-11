"""Build the portable private folio review and source package without clinical media/data."""
from pathlib import Path
import csv
import hashlib
import io
import json
import shutil
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'audit-artifacts/tactile-folio'
BASE = 'f63ba126923e7e28f7ae4b9d126f92126796f6d1'


def git(*args):
    return subprocess.check_output(['git', '-C', str(ROOT), *args])


def main():
    sha = git('rev-parse', 'HEAD').decode().strip()
    (OUT / 'source.patch').write_bytes(git('diff', '--binary', BASE, 'HEAD'))
    (OUT / 'changed-files.txt').write_bytes(git('diff', '--stat', BASE, 'HEAD'))
    shutil.copytree(ROOT / 'docs/tactile-folio', OUT / 'documents', dirs_exist_ok=True)
    films = ('desktop-drag','mobile-sheet','keyboard','reduced-motion','no-javascript')
    film_rows = {}
    for name in films:
        source = OUT / f'{name}.webm'
        if source.stat().st_size < 10000:
            raise RuntimeError('Empty/incomplete recording: ' + name)
        subprocess.run(['ffmpeg','-y','-i',str(source),'-c:v','libx264','-preset','fast','-crf','21','-pix_fmt','yuv420p','-movflags','+faststart',str(OUT/f'{name}.mp4')],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        info = json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration,size:stream=width,height,nb_frames,codec_name','-of','json',str(OUT/f'{name}.mp4')]))
        if float(info['format']['duration']) < 2 or int(info['streams'][0]['nb_frames']) < 50:
            raise RuntimeError('Truncated final film: ' + name)
        subprocess.run(['ffmpeg','-v','error','-i',str(OUT/f'{name}.mp4'),'-f','null','-'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        film_rows[name] = info
    (OUT/'recording-verification.json').write_text(json.dumps(film_rows,indent=2),encoding='utf-8')
    performance=[]
    for file in sorted((OUT/'lighthouse').glob('*.json')):
        row=json.loads(file.read_text(encoding='utf-8'))
        if row.get('runtimeError'):raise RuntimeError('Invalid Lighthouse report: '+file.name)
        a=row['audits'];performance.append([file.stem,row['finalDisplayedUrl'],round(row['categories']['performance']['score']*100),round(a['largest-contentful-paint']['numericValue']),a['cumulative-layout-shift']['numericValue']])
    with (OUT/'performance.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(['Scenario','URL','Performance','LCP ms','CLS']);w.writerows(performance)
    html=f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><meta name="robots" content="noindex,nofollow"><title>Aastha clinical folio — private review</title><style>
    *{{box-sizing:border-box}}body{{margin:0;color:#173f36;background:#f7f5ee;font:16px/1.6 system-ui,sans-serif}}main{{max-width:1500px;margin:auto;padding:35px}}h1{{font-size:clamp(2.3rem,5vw,4.8rem);line-height:1.05}}h2{{font-size:2rem}}a{{color:inherit}}p{{max-width:95ch}}figure{{margin:0}}figcaption{{padding:12px 0}}img,video{{display:block;width:100%;height:auto}}section{{margin-block:50px}}.pair{{display:grid;grid-template-columns:1fr 1fr;gap:25px}}nav{{position:sticky;top:0;background:#f7f5ee;padding:12px;z-index:2}}select{{font:inherit;padding:10px;background:transparent;color:inherit}}td,th{{text-align:left;padding:10px;border-bottom:1px solid #b3c1b3}}:focus-visible{{outline:3px solid #733047;outline-offset:4px}}@media(max-width:700px){{main{{padding:20px}}.pair{{grid-template-columns:1fr}}}}
    </style><main><p>Private Creative Director review</p><h1>A jacket to turn.<br>A question to bring.</h1><p>Checkpoint <code>{sha}</code>, based on privately accepted Atlas <code>{BASE}</code>. This milestone refines mobile Atlas discovery and adds one substantial clinical reading-column folio. One existing checklist is shared with its optional mobile sheet. The complete published guide remains in normal page flow.</p><p><a href="documents/IMPLEMENTATION.md">Implementation, dependencies and holds</a> · <a href="documents/INDEPENDENT_REVIEW.md">Independent critique</a> · <a href="source.patch">Exact patch</a> · <a href="verification.json">Final verification</a> · <a href="browser-report.json">Console/network, gestures and lifecycle</a> · <a href="source-and-bundle-audit.json">Clinical/metadata parity and bundle sizes</a> · <a href="recording-verification.json">Recording integrity</a></p>
    <section><h2>Actual motion and access</h2><div class="pair">'''
    labels={'desktop-drag':'Desktop mouse · complete drag, resistance, release, open and close','mobile-sheet':'Mobile touch · expand, read, scroll, copy, drag dismissal and restored state','keyboard':'Keyboard · native modal focus, instant height changes and Escape','reduced-motion':'Reduced motion · open jacket and immediate sheet controls','no-javascript':'No JavaScript · native checklist and complete published guide'}
    for name in films:
        html+=f'<figure><figcaption>{labels[name]}</figcaption><video controls preload="metadata" src="{name}.mp4"'+(' style="max-width:390px"' if name!='desktop-drag' else '')+'></video></figure>'
    html+='</div><p>Final recordings are nonempty, duration/frame-count checked and fully decoded. Playback sampling is not a real-device frame-rate guarantee.</p></section><nav><label>Viewport <select id="width"><option>1440</option><option>768</option><option>390</option><option>320</option></select></label></nav><section><h2>From the sidebar into the reading column</h2><div class="pair"><figure><figcaption>Accepted presentation · folio flag off</figcaption><a id="before-link" href="before/reading-1440.png"><img id="before" src="before/reading-1440.png" alt="Previous clinical guide sidebar"></a></figure><figure><figcaption>Current static accessible folio · click for full component</figcaption><a id="after-link" href="after/folio-1440-full.png"><img id="after" src="after/folio-1440.png" alt="New reading-column clinical folio"></a></figure></div></section>'
    html+='<section><h2>Mobile reading and discovery</h2><div class="pair"><figure><figcaption>Shared-node sheet · 320px</figcaption><a href="after/sheet-expanded-320.png"><img src="after/sheet-expanded-320.png" loading="lazy" alt="Expanded source reading points"></a></figure><figure><figcaption>First real Atlas guide before prominent art · 320px</figcaption><a href="after/atlas-hair-320.png"><img src="after/atlas-hair-320.png" loading="lazy" alt="Atlas guide above artwork and contact dock"></a></figure></div><p><a href="atlas-regression/browser-report.json">Full accepted Atlas interaction regression and 24 responsive specialty states</a>. Archived accepted Atlas frames remain in before/.</p></section>'
    html+='<section><h2>Measured performance</h2><table><tr><th>Scenario</th><th>Performance</th><th>LCP ms</th><th>CLS</th></tr>'+''.join('<tr>'+''.join(f'<td>{v}</td>' for v in [r[0],r[2],r[3],round(r[4],4)])+'</tr>' for r in performance)+'</table><p>Cold-navigation Lighthouse and interaction layout-shift observations are separate measurements. Original diagnostics are retained and are not counted as final passing evidence.</p></section>'
    html+='''<section><h2>Review boundary</h2><p>No patient or clinical-interest selection is transferred to a URL, persistent storage or the booking form. The source checklist copies only after an explicit click. All clinical review and media restrictions, P01/P03/P02-study holds, typographic P02 cover and Derma Dew disposition remain. No push, merge, staging or deployment took place. The folio awaits human Creative Director review.</p></section></main><script>document.querySelector('#width').addEventListener('change',e=>{const w=e.target.value;document.querySelector('#before').src='before/reading-'+w+'.png';document.querySelector('#before-link').href='before/reading-'+w+'.png';document.querySelector('#after').src='after/folio-'+w+'.png';document.querySelector('#after-link').href='after/folio-'+w+'-full.png'})</script></html>'''
    (OUT/'review.html').write_text(html,encoding='utf-8')
    archive=zipfile.ZipFile(io.BytesIO(git('archive','--format=zip','HEAD')))
    package=OUT.parent/f'Aastha-Tactile-Folio-{sha[:7]}-portable.zip'
    excluded=[]
    with zipfile.ZipFile(package,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as target:
        for item in archive.infolist():
            name=item.filename;p=Path(name)
            if item.is_dir():continue
            if '/clinical-results/' in name or name.startswith('media/') or p.suffix in {'.sqlite3','.db','.sql','.dump','.pem','.key'} or (p.name.startswith('.env') and p.name!='.env.example'):
                excluded.append(name);continue
            target.writestr('source/'+name,archive.read(item))
        for folder in [OUT,ROOT/'audit-artifacts/completion-batch-5/artwork',ROOT/'home/static/ui']:
            for file in folder.rglob('*'):
                if file.is_file() and 'raw-video' not in file.parts and 'review-motion-frames' not in file.parts:
                    target.write(file,'source/'+file.relative_to(ROOT).as_posix())
        for file in (ROOT/'home/static/css').glob('*-bundle.css'):target.write(file,'source/'+file.relative_to(ROOT).as_posix())
        target.writestr('README.txt',f'Aastha tactile folio / {sha}\nOpen source/audit-artifacts/tactile-folio/review.html.\nThe package includes tracked source, private artwork dependencies, prebuilt UI, generated stylesheet bundles, screenshots, final films, patch and validation.\nNo production data, clinical image binaries or secrets. Use only a fresh isolated fixture.\nPowerShell reconstruction steps are in the review folder RUN_LOCAL.ps1. No deployment or artwork approval is implied.\n')
        target.writestr('excluded-clinical-media-and-data.txt','\n'.join(excluded))
    with zipfile.ZipFile(package) as target:
        if target.testzip():raise RuntimeError('Invalid portable archive')
    Path(str(package)+'.sha256').write_text(hashlib.sha256(package.read_bytes()).hexdigest()+'  '+package.name+'\n',encoding='utf-8')
    print(package)


if __name__=='__main__':main()
