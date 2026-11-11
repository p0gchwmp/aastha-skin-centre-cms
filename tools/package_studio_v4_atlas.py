"""Package the single-component Atlas review; no clinical media or database export."""
from pathlib import Path
from html import escape
import csv
import hashlib
import json
import shutil
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'audit-artifacts/cursor-recovery-atlas'
BASE = '8c376e47372062e82156598cfe27155d6860890d'
KEYS = ('acne', 'pigment', 'hair', 'medical', 'laser', 'aesthetic')


def git(*args):
    return subprocess.check_output(['git', '-C', str(ROOT), *args])


def main():
    sha = git('rev-parse', 'HEAD').decode().strip()
    (OUT / 'before').mkdir(exist_ok=True)
    for width in (1440, 768, 390, 320):
        shutil.copy2(ROOT / f'audit-artifacts/completion-batch-5/after/atlas-{width}.png', OUT / f'before/atlas-{width}.png')
    video_info = {}
    for name in ('atlas-mouse', 'atlas-touch'):
        source = OUT / f'{name}.webm'
        if source.stat().st_size < 10000:
            raise RuntimeError(f'Incomplete recording: {source}')
        subprocess.run(['ffmpeg', '-y', '-i', str(source), '-c:v', 'libx264', '-preset', 'fast', '-crf', '21',
                        '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(OUT / f'{name}.mp4')], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        info = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries',
                        'format=duration,size:stream=codec_name,width,height,nb_frames', '-of', 'json', str(OUT / f'{name}.mp4')]))
        if float(info['format']['duration']) < 3 or int(info['streams'][0]['nb_frames']) < 50:
            raise RuntimeError(f'Truncated recording: {name}')
        subprocess.run(['ffmpeg', '-v', 'error', '-i', str(OUT / f'{name}.mp4'), '-f', 'null', '-'], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        video_info[name] = info
    (OUT / 'recording-verification.json').write_text(json.dumps(video_info, indent=2), encoding='utf-8')
    (OUT / 'source.patch').write_bytes(git('diff', '--binary', BASE, 'HEAD'))
    (OUT / 'changed-files.txt').write_bytes(git('diff', '--stat', BASE, 'HEAD'))
    shutil.copytree(ROOT / 'docs/cursor-recovery-atlas', OUT / 'documents', dirs_exist_ok=True)
    for name in ('asset-approval.csv', 'generation-record.json'):
        shutil.copy2(ROOT / 'docs/studio-v4-batch-5' / name, OUT / 'documents' / name)
    performance = []
    for file in sorted((OUT / 'lighthouse').glob('*.json')):
        data = json.loads(file.read_text(encoding='utf-8'))
        if data.get('runtimeError'):
            raise RuntimeError('Invalid final Lighthouse report: ' + file.name)
        audits = data['audits']
        performance.append([file.stem, data['finalDisplayedUrl'], round(data['categories']['performance']['score'] * 100),
                            round(audits['largest-contentful-paint']['numericValue']), audits['cumulative-layout-shift']['numericValue']])
    with (OUT / 'performance.csv').open('w', encoding='utf-8-sig', newline='') as file:
        writer = csv.writer(file); writer.writerow(['Scenario', 'URL', 'Performance', 'LCP ms', 'CLS']); writer.writerows(performance)
    body = f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><meta name="robots" content="noindex,nofollow"><title>Aastha Care Atlas — private review</title><style>
    *{{box-sizing:border-box}}body{{margin:0;background:#f7f5ee;color:#173f36;font:16px/1.6 system-ui,sans-serif}}main{{max-width:1500px;margin:auto;padding:35px}}h1{{font-size:clamp(2.4rem,5vw,5rem);line-height:1.05}}h2{{font-size:2rem}}a{{color:inherit}}.pair{{display:grid;grid-template-columns:1fr 1fr;gap:25px}}figure{{margin:0}}figcaption{{padding:12px 0}}img,video{{display:block;width:100%;height:auto}}section{{margin-block:50px}}nav{{position:sticky;top:0;padding:12px 0;background:#f7f5ee;z-index:2}}select{{padding:10px;font:inherit;color:inherit;background:transparent}}:focus-visible{{outline:3px solid #74253d;outline-offset:4px}}p{{max-width:95ch}}table{{border-collapse:collapse}}td,th{{padding:10px;text-align:left;border-bottom:1px solid #aebfb3}}@media(max-width:700px){{main{{padding:20px}}.pair{{grid-template-columns:1fr}}}}
    </style><main><p>Atlas only · private Creative Director review</p><h1>Six specialties.<br>One living spread.</h1><p>Current source <code>{sha}</code>, based on Batch 5 <code>{BASE[:7]}</code>. Cursor <code>2e56ba2</code> was audited, not merged. The current CMS images and published destinations are retained. The tactile folio remains deferred until human review.</p>
    <p><a href="documents/SOURCE_AUDIT.md">KEEP / REIMPLEMENT / DISCARD source audit</a> · <a href="documents/IMPLEMENTATION.md">Exact implementation and review boundary</a> · <a href="documents/INDEPENDENT_REVIEW.md">Independent critique</a> · <a href="source.patch">Git patch</a> · <a href="verification.json">Final checkpoint checks</a> · <a href="browser-report.json">Console, network, Flip frames, listener/observer lifecycle and layout shifts</a></p>
    <section><h2>The actual interaction</h2><div class="pair"><figure><figcaption>Mouse · spatial exchange, rapid changes, global Pause, keyboard focus and reduced motion</figcaption><video controls preload="metadata" src="atlas-mouse.mp4"></video></figure><figure><figcaption>Touch · actual specialty selections, clinical destination and browser Back</figcaption><video style="max-width:390px" controls preload="metadata" src="atlas-touch.mp4"></video></figure></div><p>Both recordings are nonempty, duration/frame-count checked and fully decoded. See <a href="recording-verification.json">recording verification</a>. The original WebM files are also included. The film's sampling rate is not a claim about browser rendering performance.</p></section>
    <nav><label>Viewport <select id="width"><option>1440</option><option>768</option><option>390</option><option>320</option></select></label> <label>Specialty <select id="key">''' + ''.join(f'<option value="{key}">{key.title()}</option>' for key in KEYS) + '''</select></label></nav>
    <section><h2>Before and current</h2><div class="pair"><figure><figcaption>Batch 5 initial Atlas · preserved checkpoint</figcaption><a id="before-link" href="before/atlas-1440.png"><img id="before" src="before/atlas-1440.png" alt="Batch 5 original Atlas"></a></figure><figure><figcaption>Current selected spread · click for the complete component</figcaption><a id="after-link" href="after/acne-1440-full.png"><img id="after" src="after/acne-1440.png" alt="Current selected Atlas composition"></a></figure></div></section>
    <section><h2>Six current compositions</h2><div class="pair">''' + ''.join(f'<figure><figcaption>{key.title()} · <a href="after/{key}-390-full.png">phone</a> / <a href="after/{key}-320-full.png">320px</a></figcaption><a href="after/{key}-1440-full.png"><img src="after/{key}-1440.png" loading="lazy" alt="Current {key} spread"></a></figure>' for key in KEYS) + '</div></section>'
    body += '<section><h2>Performance measurements</h2><table><tr><th>Scenario</th><th>Performance</th><th>LCP ms</th><th>CLS</th></tr>' + ''.join('<tr>' + ''.join(f'<td>{escape(str(x))}</td>' for x in [row[0], row[2], row[3], round(row[4], 4)]) + '</tr>' for row in performance) + '</table><p>Initial-navigation Lighthouse measurements are separate from the actual interaction layout-shift observer values in browser-report.json.</p></section>'
    body += '''<section><h2>Approval holds</h2><p>The six conceptual artworks retain their Batch 5 rights, clinical-context and owner-approval status. No generated image is a patient, practitioner, clinic, device, anatomy or clinical outcome. The rejected cream ceramic is excluded. P01/P03, P02 studies, Derma Dew, clinical media and medical review decisions remain held. This review does not authorize the folio or publication.</p></section></main><script>const width=document.querySelector('#width'),key=document.querySelector('#key');function update(){document.querySelector('#before').src='before/atlas-'+width.value+'.png';document.querySelector('#before-link').href='before/atlas-'+width.value+'.png';document.querySelector('#after').src='after/'+key.value+'-'+width.value+'.png';document.querySelector('#after-link').href='after/'+key.value+'-'+width.value+'-full.png'}width.addEventListener('change',update);key.addEventListener('change',update);</script></html>'''
    (OUT / 'review.html').write_text(body, encoding='utf-8')
    package = OUT.parent / f'Aastha-Care-Atlas-{sha[:7]}-review.zip'
    changed = git('diff', '--name-only', BASE, 'HEAD').decode().splitlines()
    with zipfile.ZipFile(package, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for file in OUT.rglob('*'):
            if file.is_file() and 'raw-video' not in file.parts and 'review-motion-frames' not in file.parts:
                archive.write(file, 'review/' + file.relative_to(OUT).as_posix())
        for name in changed:
            archive.writestr('changed-source/' + name, git('show', 'HEAD:' + name))
        archive.writestr('README.txt', f'Aastha Care Atlas review / {sha}\nOpen review/review.html.\nThis is a review plus source-delta package against Batch 5 {BASE}; it is not a new standalone site.\nThe existing Batch 5 private artwork renditions and CMS fixtures remain in their original worktree/package.\nUse tools.studio_v4_atlas_settings on loopback for the current Atlas; keep production databases disconnected.\nNo clinical-media binaries, live databases, secrets or note transfers are exported. No deployment or folio integration is authorized.\n')
    with zipfile.ZipFile(package) as archive:
        if archive.testzip():
            raise RuntimeError('ZIP integrity check failed')
    digest = hashlib.sha256(package.read_bytes()).hexdigest()
    Path(str(package) + '.sha256').write_text(digest + '  ' + package.name + '\n', encoding='utf-8')
    print(package)


if __name__ == '__main__':
    main()
