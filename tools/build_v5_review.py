"""Package explicit public review artifacts only; never include runtime DB/media."""
from pathlib import Path
import html
import json
import shutil
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "audit-artifacts" / "v5-review"
OUT.mkdir(parents=True, exist_ok=True)


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True, encoding="utf-8").strip()


def shot(file, caption):
    return f'<figure><a href="{html.escape(file)}" target="_blank"><img loading="lazy" src="{html.escape(file)}" alt="{html.escape(caption)}"></a><figcaption>{html.escape(caption)}</figcaption></figure>'


docs = ["AASTHA_V5_DIRECTION.md", "AASTHA_V5_REVIEW.md", "AASTHA_IMAGE_LICENSE_MANIFEST.md"]
for name in docs:
    shutil.copyfile(ROOT / "docs" / name, OUT / name)
shutil.copyfile(ROOT / "DESIGN.md", OUT / "DESIGN.md")
shutil.copyfile(ROOT / ".impeccable" / "design.json", OUT / "design.json")
for name in ["v5-rollback-tests.log", "v5-rollback-corrected.log", "v5-enabled-tests.log", "v5-build.log"]:
    source = ROOT / "audit-artifacts" / name
    if source.exists():
        shutil.copyfile(source, OUT / name)

revision = {"branch": git("branch", "--show-current"), "sha": git("rev-parse", "HEAD"), "v4": "462beb0", "preservation_checkpoint": "50280bb", "preview": "http://127.0.0.1:8005/?prototype=v5", "backup": "C:/Projects/aastha-v4-safety-20261031", "deployed": False, "scope": "local creative review only"}
(OUT / "git-checkpoint.json").write_text(json.dumps(revision, indent=2), encoding="utf-8")
(OUT / "source.patch").write_text(subprocess.check_output(["git", "diff", "50280bb", "HEAD", "--", "home", "tools", "docs", "PRODUCT.md", "DESIGN.md", ".impeccable/design.json"], cwd=ROOT, text=True, encoding="utf-8"), encoding="utf-8")

comparisons = ''.join(shot(f"comparisons/{name}-desktop.png", label) for name, label in [("original-concept", "Original owned editorial concept"), ("living-skin", "Preserved Living Skin"), ("v3", "Preserved V3"), ("v4-A", "V4 / Newsreader"), ("v4-B", "V4 / Cormorant"), ("v4-C", "V4 / Instrument Serif")])
v5 = ''.join(shot(f"{name}-cover.png", label) for name, label in [("desktop-1440x900", "V5 / 1440 × 900"), ("desktop-1440x1000", "V5 / 1440 × 1000"), ("tablet-768x1024", "V5 / 768 × 1024"), ("mobile-390x844", "V5 / 390 × 844")])
states = ''.join(shot(name, label) for name, label in [("transition-line.png", "Care line before transformation"), ("transition-mid.png", "Intermediate transformation"), ("transition-field.png", "Complete concern field"), ("desktop-1440x900-hair-selection.png", "Desktop: hair reading choices"), ("mobile-390x844-hair-selection.png", "Mobile: hair reading choices"), ("reduced-motion.png", "Reduced motion"), ("dark-desktop.png", "Dark system preference: same legible candidate"), ("no-javascript-mobile.png", "No JavaScript: published guide links")])
evidence = ''.join(f'<li><a href="{name}">{label}</a></li>' for name, label in [("AASTHA_V5_REVIEW.md", "Handoff and exact limitations"), ("AASTHA_V5_DIRECTION.md", "Five problems / five strengths / direction"), ("AASTHA_IMAGE_LICENSE_MANIFEST.md", "Photography provenance and permission"), ("image-hashes.json", "Original V4 image hashes"), ("verification.json", "Browser / axe / routes / focus / reduced motion"), ("technical-verification.json", "Tests and build bound to the source SHA"), ("git-checkpoint.json", "Branch, SHA and preservation checkpoint"), ("hallmark-report.txt", "Hallmark report, warnings retained"), ("impeccable-detector.json", "Impeccable detector"), ("source.patch", "Reviewable source diff"), ("DESIGN.md", "Candidate design record"), ("comparisons/browser-autopsy.json", "Read-only reference browser evidence")])
page = f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Aastha V5 — local creative review</title><style>body{{font:16px/1.6 system-ui,sans-serif;margin:0;background:#fdfcfe;color:#372733}}main{{max-width:1440px;margin:auto;padding:40px 5%}}h1{{font-size:clamp(32px,5vw,64px);line-height:1.1}}h2{{margin-top:64px;font-size:30px}}a{{color:#722c46}}.grid{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:24px}}figure{{margin:0}}img{{display:block;width:100%;height:420px;object-fit:contain;object-position:top;background:#eee8f1}}figcaption{{padding:12px 0}}video{{width:100%;max-height:800px;background:#eee8f1}}.note{{max-width:78ch}}code{{overflow-wrap:anywhere}}@media(max-width:700px){{.grid{{grid-template-columns:1fr}}img{{height:auto;max-height:720px}}}}</style><main>
<h1>Aastha. A new conversation.</h1><p class="note">V5 local experiment: cover, care-line transition and concern discovery. Owner and ChatGPT creative approval pending. No push or deployment.</p><p><a href="http://127.0.0.1:8005/?prototype=v5">Open the functioning local CMS preview</a></p><p><code>{revision['branch']} / {revision['sha']}</code></p>
<h2>The candidate</h2><div class="grid">{v5}</div><h2>See it move</h2><video controls preload="metadata" src="v5-interaction.webm"></video>
<h2>From a line of care to a useful choice</h2><div class="grid">{states}</div>
<h2>The existing work, preserved</h2><div class="grid">{comparisons}</div>
<h2>Critique and verification</h2><p class="note">Independent review: four material findings resolved; originality remains partial. The candidate is clearer than V4, while its creative leap over the original remains a review decision. The mobile LCP release problem remains open. Automated checks do not establish full WCAG or real-device performance.</p><ul>{evidence}</ul>
<p class="note">Click a screenshot to inspect its full resolution. This folder and the WebM work offline; the interactive CMS preview requires the existing repository and the local server. The archive excludes all databases, runtime media, credentials and private material.</p></main></html>'''
(OUT / "index.html").write_text(page, encoding="utf-8")
archive = ROOT / "audit-artifacts" / "v5-review.zip"
with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as bundle:
    for source in OUT.rglob("*"):
        if source.is_file() and "recordings" not in source.parts:
            bundle.write(source, "v5-review/" + source.relative_to(OUT).as_posix())
print(f"Review: {OUT / 'index.html'}\nArchive: {archive}")
