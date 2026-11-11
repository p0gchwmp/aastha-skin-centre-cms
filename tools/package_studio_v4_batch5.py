"""Assemble a local review board and portable, clinical-media-free source ZIP."""
from pathlib import Path
import csv
import io
import json
import shutil
import subprocess
import zipfile
from html import escape

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "audit-artifacts/completion-batch-5"
BASE = "8d4466088fba8cc1d7daba0477fb27e54ffd59c9"


def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args])


def main():
    before = OUT / "before"
    before.mkdir(exist_ok=True)
    names = {"collection": "collection", "exhibition": "exhibition", "atlas": "atlas",
             "treatments": "treatments", "concerns": "concerns", "guide": "laser",
             "journal": "journal", "doctor": "doctor", "karan": "karan", "paloura": "paloura"}
    for current, old in names.items():
        for width in (1440, 768, 390, 320):
            source = ROOT / f"audit-artifacts/completion-batch-4/after/{old}-{width}.png"
            if source.exists():
                shutil.copy2(source, before / f"{current}-{width}.png")
    for old, new in (("collection-before.mp4", "collection-older-photographic.mp4"),
                     ("collection-after.mp4", "collection-batch4-compact.mp4")):
        shutil.copy2(ROOT / "audit-artifacts/completion-batch-4" / old, OUT / new)
    for name in ("collection-cinematic", "mobile-discovery"):
        subprocess.run(["ffmpeg", "-y", "-i", str(OUT / f"{name}.webm"), "-c:v", "libx264",
                        "-preset", "fast", "-crf", "22", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                        str(OUT / f"{name}.mp4")], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    sha = git("rev-parse", "HEAD").decode().strip()
    (OUT / "source.patch").write_bytes(git("diff", "--binary", BASE, "HEAD"))
    (OUT / "changed-files.txt").write_bytes(git("diff", "--stat", BASE, "HEAD"))
    for folder in (ROOT / "docs/studio-v4-batch-5",):
        shutil.copytree(folder, OUT / "ledgers", dirs_exist_ok=True)
    shutil.copy2(ROOT / "docs/STUDIO_V4_BATCH_5.md", OUT / "STUDIO_V4_BATCH_5.md")
    performance = []
    for file in sorted((OUT / "lighthouse-final").glob("*.json")):
        data = json.loads(file.read_text(encoding="utf-8"))
        if data.get("runtimeError"):
            continue
        audits = data["audits"]
        performance.append([file.stem, data["finalDisplayedUrl"],
                            round(data["categories"]["performance"]["score"] * 100),
                            round(audits["largest-contentful-paint"]["numericValue"]),
                            round(audits["cumulative-layout-shift"]["numericValue"], 4),
                            round(audits["total-blocking-time"]["numericValue"])])
    with (OUT / "performance.csv").open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["Scenario", "URL", "Performance", "LCP ms", "CLS", "TBT ms"])
        writer.writerows(performance)
    comparisons = []
    for name in ("collection", "exhibition", "atlas", "treatments", "concerns", "guide", "journal"):
        comparisons.append(f'<section><h2>{escape(name.title())}</h2><div class="pair">' + ''.join(
            f'<figure><figcaption>{label}</figcaption><a data-shot="{side}/{name}" href="{side}/{name}-1440.png"><img data-shot="{side}/{name}" src="{side}/{name}-1440.png" loading="lazy" alt="{label} {name}, 1440 pixels"></a></figure>'
            for side, label in (("before", "Batch 4 · 8d44660"), ("after", "Batch 5 · private candidate"))) + '</div></section>')
    films = ''.join(f'<figure><figcaption>{label}</figcaption><video controls preload="metadata" src="{file}.mp4"></video></figure>' for file, label in (
        ("collection-older-photographic", "Earlier photographic motion · ff5e831 · historical reference, prior media is not approved"),
        ("collection-batch4-compact", "Batch 4 compact · 8d44660 · accepted engineering, rejected art direction"),
        ("collection-cinematic", "Batch 5 · new descending / gathering / settling implementation")))
    rows = ''.join('<tr>' + ''.join(f'<td>{escape(str(x))}</td>' for x in [r[0], r[2], r[3], r[4], r[5]]) + '</tr>' for r in performance)
    board = '''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><meta name="robots" content="noindex,nofollow"><title>Aastha — Batch 5 private review</title><style>
    *{box-sizing:border-box}body{margin:0;background:#f7f5ee;color:#173f36;font:16px/1.6 system-ui,sans-serif}header,main{max-width:1500px;margin:auto;padding:35px}h1{font-size:clamp(2rem,5vw,4rem);line-height:1.05}h2{font-size:2rem}a{color:inherit}button,select{font:inherit;padding:10px;border:1px solid;background:transparent;color:inherit}nav{position:sticky;top:0;background:#f7f5ee;border-block:1px solid #b9c7bd;padding:12px;z-index:3}.pair,.films{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:24px}.films{grid-template-columns:repeat(3,minmax(0,1fr))}figure{margin:0}figcaption{padding:10px 0}img,video{display:block;width:100%;height:auto}section{margin-block:50px}table{border-collapse:collapse;width:100%}td,th{text-align:left;border-bottom:1px solid #a8b9ad;padding:9px}.art{display:grid;grid-template-columns:repeat(3,1fr);gap:15px}.art img{max-height:420px;object-fit:contain;background:#eee}p{max-width:90ch}:focus-visible{outline:3px solid #74253d;outline-offset:4px}@media(max-width:700px){header,main{padding:20px}.pair,.films{grid-template-columns:1fr}.art{grid-template-columns:repeat(2,1fr)}}
    </style><header><p>Private Creative Director review · no publication clearance</p><h1>Aastha.<br>Material, image and motion.</h1>'''
    board += f'<p>Source checkpoint <code>{sha}</code>, based on <code>{BASE[:7]}</code>. Six conceptual generated studies are shown in actual CMS-rendered compositions. Artwork rights, clinical context and owner approval remain pending. The rejected cream ceramic is excluded from all page placements.</p>'
    board += '<p><a href="STUDIO_V4_BATCH_5.md">Implementation and task register</a> · <a href="ledgers/INDEPENDENT_REVIEW.md">Independent critique</a> · <a href="ledgers/asset-approval.csv">Approval ledger</a> · <a href="artwork/generation-record.json">Full prompts and provenance</a> · <a href="browser-report.json">Browser checks and transfer bytes</a> · <a href="verification-summary.json">Exact-checkpoint verification</a> · <a href="source.patch">Source patch</a></p></header><main>'
    board += '<section><h2>Three collection versions</h2><div class="films">' + films + '</div><p>The older photographic baseline had 1,450 px beyond its 620 px stage. Batch 4 removed the sticky runway. The third version adds 640 px beyond a 702 px stage at 1440 × 900. Its first hit-tested guide appears before the sticky start; all six settle into direct links. The recordings include scroll, pause and keyboard focus.</p><h3>Touch discovery with reduced motion</h3><video style="max-width:390px" controls preload="metadata" src="mobile-discovery.mp4"></video></section>'
    board += '<nav><label for="width">Compare viewport </label><select id="width"><option>1440</option><option>768</option><option>390</option><option>320</option></select><span> px · click a frame for the full-resolution image</span></nav>' + ''.join(comparisons)
    board += '<section><h2>Original material studies</h2><p>Text-only generation, no reference image inputs. These are editorial metaphors. They depict no actual patient, practitioner, premises, medical equipment, anatomy or treatment outcome.</p><div class="art">' + ''.join(f'<figure><img src="artwork/renditions/{key}-640.webp" loading="lazy" alt="Conceptual {key} material study"><figcaption>{key.title()} · private candidate</figcaption></figure>' for key in ('acne','pigment','hair','medical','laser','aesthetic')) + '</div></section>'
    board += '<section><h2>Measured performance</h2><p>Lighthouse cold-navigation mobile/desktop reports use local production-like delivery. Full discovery image-body bytes are reported separately in the browser report, including reuse and larger exhibition renditions. Initial diagnostic runs are retained.</p><table><tr><th>Scenario</th><th>Performance</th><th>LCP ms</th><th>CLS</th><th>TBT ms</th></tr>' + rows + '</table></section>'
    board += '''</main><script>document.querySelector('#width').addEventListener('change',e=>{for(const item of document.querySelectorAll('[data-shot]')){const file=item.dataset.shot+'-'+e.target.value+'.png';if(item.tagName==='IMG'){item.src=file;item.alt=item.alt.replace(/[0-9]+ pixels/,e.target.value+' pixels')}else item.href=file}})</script></html>'''
    (OUT / "review.html").write_text(board, encoding="utf-8")
    package = OUT.parent / f"Aastha-Studio-V4-Batch5-{sha[:7]}-portable.zip"
    archive = zipfile.ZipFile(io.BytesIO(git("archive", "--format=zip", "HEAD")))
    exclusions = []
    with zipfile.ZipFile(package, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as target:
        for item in archive.infolist():
            name = item.filename
            p = Path(name)
            if item.is_dir():
                continue
            if '/clinical-results/' in name or name.startswith('media/') or p.suffix in {'.sqlite3', '.db', '.sql', '.dump'} or (p.name.startswith('.env') and p.name != '.env.example'):
                exclusions.append(name)
                continue
            target.writestr('source/' + name, archive.read(item))
        for file in OUT.rglob('*'):
            if file.is_file() and 'raw-video' not in file.parts and 'draft' not in file.parts:
                target.write(file, 'source/audit-artifacts/completion-batch-5/' + file.relative_to(OUT).as_posix())
        target.writestr('README.txt', f'Aastha Studio V4 Batch 5 / {sha}\nOpen source/audit-artifacts/completion-batch-5/review.html for the review.\nSource, candidate originals, responsive renditions, prompts, before/after and recordings included.\nNo live data or secrets. Existing clinical-result image binaries are deliberately excluded.\nFor a local CMS preview create a new isolated SQLite fixture using source/docs instructions; do not connect a production database.\nPrivate settings: tools.studio_v4_cinematic_settings. Build frontend and release styles then collectstatic.\nNo artwork publication approval or deployment authorization is implied.\n')
        target.writestr('excluded-clinical-media.txt', '\n'.join(exclusions))
    print(package)


if __name__ == '__main__':
    main()
