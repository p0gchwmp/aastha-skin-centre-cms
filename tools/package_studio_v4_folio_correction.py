"""Package the targeted folio correction as a private, data-free source/review archive."""
from pathlib import Path
import csv
import hashlib
import io
import json
import shutil
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'audit-artifacts/folio-creative-correction'
BASE = 'e081f156a8f9deacdbb1124155697284f7a86f16'
FILMS = {'desktop-drag': 'Mouse: attached jacket, resistance, release, open and close',
         'mobile-sheet': 'Touch: one shared checklist, drag, scroll, copy and dismissal',
         'keyboard': 'Keyboard: sheet focus, height control and Escape',
         'reduced-motion': 'Reduced motion: static paper without mechanical clutter',
         'no-javascript': 'No JavaScript: published policy, checklist and complete guide'}
THEMES = {'acne': 'Acne & scars', 'pigment': 'Pigmentation', 'hair': 'Hair & scalp',
          'medical': 'Medical dermatology', 'laser': 'Laser care', 'aesthetic': 'Aesthetic care'}


def git(*args):
    return subprocess.check_output(['git', '-C', str(ROOT), *args])


def main():
    sha = git('rev-parse', 'HEAD').decode().strip()
    if sha == BASE or git('diff', 'HEAD', '--name-only').strip():
        raise RuntimeError('Commit the complete correction before packaging its evidence.')
    verification = json.loads((OUT/'verification.json').read_text(encoding='utf-8'))
    if verification.get('sourceSha') != sha:
        raise RuntimeError('Final verification must belong to the packaged checkpoint.')
    (OUT/'source.patch').write_bytes(git('diff', '--binary', BASE, 'HEAD'))
    (OUT/'changed-files.txt').write_bytes(git('diff', '--stat', BASE, 'HEAD'))
    shutil.copytree(ROOT/'docs/folio-creative-correction', OUT/'documents', dirs_exist_ok=True)
    recordings = {}
    for name in FILMS:
        source = OUT/f'{name}.webm'
        assert source.stat().st_size > 10000, f'Incomplete recording: {name}'
        target = OUT/f'{name}.mp4'
        subprocess.run(['ffmpeg','-y','-i',str(source),'-c:v','libx264','-preset','fast','-crf','21','-pix_fmt','yuv420p','-movflags','+faststart',str(target)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        probe = json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration,size:stream=codec_name,nb_frames,width,height','-of','json',str(target)]))
        assert float(probe['format']['duration']) > 2 and int(probe['streams'][0]['nb_frames']) >= 50
        subprocess.run(['ffmpeg','-v','error','-i',str(target),'-f','null','-'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        recordings[name] = probe
    (OUT/'recording-verification.json').write_text(json.dumps(recordings,indent=2),encoding='utf-8')
    performances = []
    for file in sorted((OUT/'lighthouse').glob('*.json')):
        report = json.loads(file.read_text(encoding='utf-8'))
        assert not report.get('runtimeError'), file.name
        audits = report['audits']
        performances.append([file.stem,round(report['categories']['performance']['score']*100),round(audits['largest-contentful-paint']['numericValue']),audits['cumulative-layout-shift']['numericValue']])
    with (OUT/'performance.csv').open('w',encoding='utf-8-sig',newline='') as file:
        writer=csv.writer(file);writer.writerow(['Scenario','Performance','LCP ms','CLS']);writer.writerows(performances)
    styles='''*{box-sizing:border-box}body{margin:0;color:#183d36;background:#f7f6f0;font:16px/1.6 system-ui,sans-serif}main{max-width:1500px;margin:auto;padding:32px}h1{font-size:clamp(2.3rem,5vw,5rem);line-height:1.06;max-width:16ch}h2{font-size:2rem}a{color:inherit}p{max-width:95ch}figure{margin:0}figcaption{padding:10px 0}img,video{display:block;width:100%;height:auto}section{margin-block:45px}.pair{display:grid;grid-template-columns:1fr 1fr;gap:24px}.materials{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:24px}.poses{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:12px}.poses img{border:1px solid #b7c8be}nav{position:sticky;top:0;z-index:2;background:#f7f6f0;padding:12px 0}select{padding:10px;font:inherit;background:transparent;color:inherit}td,th{text-align:left;padding:10px;border-bottom:1px solid #b7c8be}:focus-visible{outline:3px solid #712b44;outline-offset:4px}@media(max-width:750px){main{padding:20px}.pair{grid-template-columns:1fr}.materials{grid-template-columns:1fr 1fr}.poses{grid-template-columns:1fr 1fr}}'''
    theme_figures=''.join(f'<figure><figcaption>{label}</figcaption><a href="after/theme-{key}.png"><img src="after/theme-{key}-material.png" alt="{label} jacket, endpaper palette and monograph"></a></figure>' for key,label in THEMES.items())
    (OUT/'themes.html').write_text(f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Six folio materials — private review</title><style>{styles}</style><main><h1>Six folio materials.</h1><p>One existing Wagtail component, six controlled editorial themes. Private candidate / {sha}. Click any material to inspect its complete reading-column context.</p><div class="materials">{theme_figures}</div></main></html>',encoding='utf-8')
    html=f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><meta name="robots" content="noindex,nofollow"><title>Aastha folio correction — private review</title><style>{styles}</style><main><p>Private Creative Director review / 16 November 2026</p><h1>A useful opening.<br>A connected jacket.</h1><p>Checkpoint <code>{sha}</code>, based on <code>{BASE}</code>. This is a targeted correction of the existing folio. The accepted Care Atlas retains its six compositions and GSAP Flip; only its complete lower guide lists, featured-shortcut naming and tap highlight are polished.</p><p><a href="source.patch">Exact Git patch</a> · <a href="verification.json">Final verification</a> · <a href="browser-report.json">Browser, input, lifecycle and privacy</a> · <a href="source-and-bundle-audit.json">All 37 eligible guides and clinical/SEO parity</a> · <a href="documents/IMPLEMENTATION.md">Source changes and safeguards</a> · <a href="documents/CREATIVE_CRITIQUE.md">Updated creative critique</a> · <a href="OWNER_INDEPENDENT_REVIEW.txt">Owner-supplied independent review</a></p>'
    html+='<section><h2>Actual motion and reading</h2><div class="pair">'
    for name,label in FILMS.items():
        html+=f'<figure><figcaption>{label}</figcaption><video controls preload="metadata" src="{name}.mp4"'+(' style="max-width:390px"' if name!='desktop-drag' else '')+'></video></figure>'
    html+='</div><p>Every final film is duration/frame-count checked and fully decoded. The complete published guide remains independently accessible. Physical-handset frame pacing is outside this browser review.</p></section>'
    html+='<nav><label>Viewport <select id="width"><option>1440</option><option>768</option><option>390</option><option>320</option></select></label></nav><section><h2>Editorial correction at four widths</h2><div class="pair"><figure><figcaption>Before / e081f15</figcaption><a id="before-link" href="before/folio-1440-full.png"><img id="before" src="before/folio-1440.png" alt="Earlier folio with repeated source opening"></a></figure><figure><figcaption>After / readable static presentation</figcaption><a id="after-link" href="after/folio-1440-full.png"><img id="after" src="after/folio-1440.png" alt="Corrected consultation policy and single source checklist"></a></figure></div></section>'
    html+='<section><h2>Mid-turn comparison / 1440px</h2><p>Actual captured native-pointer poses. The original handle stays behind; the corrected handle travels on the jacket. Click a frame for its original resolution.</p><h3>Before</h3><div class="poses">'
    for dx in [0,70,140,210,300]:
        html+=f'<figure><figcaption>Δx {0 if dx==0 else -dx}px</figcaption><a href="before/pose-material-1440-{dx}.png"><img src="before/pose-material-1440-{dx}.png" alt="Earlier drag pose {dx} pixels"></a></figure>'
    html+='</div><h3>After</h3><div class="poses">'
    for dx in [0,70,140,210,300]:
        html+=f'<figure><figcaption>Δx {0 if dx==0 else -dx}px</figcaption><a href="after/pose-material-1440-{dx}.png"><img src="after/pose-material-1440-{dx}.png" alt="Attached handle at drag pose {dx} pixels"></a></figure>'
    html+='</div><p>All twenty new drag poses at 1440, 768, 390 and 320 are also included in after/ and measured in the browser report. Geometry is checked while native pointer capture remains active.</p></section>'
    html+=f'<section><h2>Six specialty materials</h2><p><a href="themes.html">Open the complete material board</a>. Labels and section counts come from the existing topic mapping and current published guides.</p><div class="materials">{theme_figures}</div></section>'
    html+='<section><h2>The exact empty-sheet defect</h2><div class="pair"><figure><figcaption>Before / inner summary collapsed</figcaption><img src="before/sheet-empty-390.png" loading="lazy" alt="Old dialog with its reading checklist collapsed"></figure><figure><figcaption>After / one header and permanently available checklist</figcaption><img src="after/empty-modal-regression.png" loading="lazy" alt="Corrected shared checklist survives repeated header and keyboard interaction"></figure></div><p>The new checklist has no details/summary state. The same inputs retain their page-local selections through sheet moves, close and Escape, and clear on reload. No reading-interest selection enters storage, URLs, analytics or requests.</p></section>'
    html+='<section><h2>Measured performance</h2><table><tr><th>Scenario</th><th>Performance</th><th>LCP ms</th><th>CLS</th></tr>'+''.join('<tr>'+''.join(f'<td>{value}</td>' for value in row)+'</tr>' for row in performances)+'</table><p>One cold local navigation per scenario. The private review is intentionally noindex. The full Atlas regression is in <a href="atlas-regression/browser-report.json">its separate report</a>.</p></section>'
    html+='''<section><h2>Review boundary</h2><p>The folio revision awaits human Creative Director review. All artwork, licensing and clinical holds remain, including P01/P03/P02 studies, Derma Dew, clinical-result media and nineteen local-only area routes. The P02 typographic cover and accepted image-led Batch 5 direction are preserved. No push, merge, staging, deployment or production CMS change took place.</p></section></main><script>document.querySelector('#width').addEventListener('change',e=>{const w=e.target.value;document.querySelector('#before').src='before/folio-'+w+'.png';document.querySelector('#before-link').href='before/folio-'+w+'-full.png';document.querySelector('#after').src='after/folio-'+w+'.png';document.querySelector('#after-link').href='after/folio-'+w+'-full.png'})</script></html>'''
    (OUT/'review.html').write_text(html,encoding='utf-8')
    archive=zipfile.ZipFile(io.BytesIO(git('archive','--format=zip','HEAD')))
    package=OUT.parent/f'Aastha-Folio-Correction-{sha[:7]}-portable.zip'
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
                if file.is_file() and not {'raw-video','draft','diagnostics'}.intersection(file.parts):
                    target.write(file,'source/'+file.relative_to(ROOT).as_posix())
        for file in (ROOT/'home/static/css').glob('*-bundle.css'):
            target.write(file,'source/'+file.relative_to(ROOT).as_posix())
        target.writestr('README.txt',f'Aastha targeted folio correction / {sha}\nBase / {BASE}\nOpen source/audit-artifacts/folio-creative-correction/review.html.\nThe package includes tracked source, exact patch, private artwork dependencies, prebuilt UI, stylesheet bundles, responsive/pose/theme captures, playable films and final verification.\nNo patient-result binaries, database or secrets are included. RUN_LOCAL.ps1 reconstructs a fresh isolated fixture. Earlier development diagnostics and all prior checkpoints remain preserved in the original worktree.\nNo publication or artwork/clinical approval is implied.\n')
        target.writestr('excluded-clinical-media-and-data.txt','\n'.join(excluded))
    with zipfile.ZipFile(package) as target:
        assert target.testzip() is None
    Path(str(package)+'.sha256').write_text(hashlib.sha256(package.read_bytes()).hexdigest()+'  '+package.name+'\n',encoding='utf-8')
    print(package)


if __name__=='__main__':main()
