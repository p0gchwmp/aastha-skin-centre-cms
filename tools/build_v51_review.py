"""Portable V5/V5.1 review, containing only explicitly selected public artifacts."""
import html
import json
import shutil
import subprocess
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "audit-artifacts" / "v51-review"
BEFORE = OUT / "before"
BEFORE.mkdir(parents=True, exist_ok=True)


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True, encoding="utf-8").strip()


def shot(file, label):
    return f'<figure><a href="{file}" target="_blank"><img loading="lazy" src="{file}" alt="{html.escape(label)}"></a><figcaption>{html.escape(label)}</figcaption></figure>'


for name in ["desktop-1440x900-cover.png", "desktop-1440x1000-cover.png", "tablet-768x1024-cover.png", "mobile-390x844-cover.png", "desktop-1440x900-concerns.png", "desktop-1440x900-hair-selection.png", "mobile-390x844-hair-selection.png"]:
    shutil.copyfile(ROOT / "audit-artifacts/v5-review" / name, BEFORE / name)
shutil.copyfile(ROOT / "audit-artifacts/v5-review/comparisons/original-concept-desktop.png", BEFORE / "original-concept.png")
for name in ["AASTHA_V51_EDITORIAL_FOLIO.md", "AASTHA_V51_IMAGE_REQUIREMENTS.md", "AASTHA_V51_DESIGN.md", "aastha-v51-design.json", "AASTHA_IMAGE_LICENSE_MANIFEST.md"]:
    source = ROOT / "docs" / name
    if source.exists():
        shutil.copyfile(source, OUT / name)
for source in (ROOT / "audit-artifacts").glob("v51-*.log"):
    shutil.copyfile(source, OUT / source.name)
checkpoint = {"branch": git("branch", "--show-current"), "sha": git("rev-parse", "HEAD"), "base": "00d9d88", "backup": "C:/Projects/aastha-v5-safety-20261101", "preview": "http://127.0.0.1:8008/?prototype=v5-1", "preserved_v5": "http://127.0.0.1:8008/?prototype=v5", "deployed": False}
(OUT / "git-checkpoint.json").write_text(json.dumps(checkpoint, indent=2), encoding="utf-8")
(OUT / "source.patch").write_text(git("diff", "00d9d88", "HEAD", "--", "home", "tools", "docs", "aastha_cms"), encoding="utf-8")

comparison = ''.join(shot("before/" + file, "V5 / " + label) + shot(file, "V5.1 / " + label) for file, label in [("desktop-1440x900-cover.png", "desktop cover"), ("mobile-390x844-cover.png", "mobile cover"), ("desktop-1440x900-hair-selection.png", "selected concern"), ("mobile-390x844-hair-selection.png", "mobile guide")])
states = ''.join(shot(file, label) for file, label in [("desktop-1440x1000-cover.png", "1440 × 1000"), ("tablet-768x1024-cover.png", "768 × 1024"), ("desktop-1440x900-concerns.png", "Resolved editorial index"), ("mobile-390x844-concerns.png", "Mobile index"), ("transition-line.png", "Cover becomes care line"), ("transition-mid.png", "Native-scroll transition"), ("transition-field.png", "Index settles in normal page flow"), ("reduced-motion.png", "Reduced motion"), ("no-javascript-mobile.png", "No-JS published guide links")])
studies = shot("type-manrope.png", "Manrope on the same V5.1 composition") + shot("desktop-1440x900-cover.png", "Upright Cormorant 600 / Manrope UI") + shot("proposition-personal.png", "V5 proposition in the new composition") + shot("before/original-concept.png", "Original owned concept reference, captured31 October")
links = ''.join(f'<li><a href="{file}">{label}</a></li>' for file, label in [("AASTHA_V51_EDITORIAL_FOLIO.md", "Screenshot critique and direction"), ("AASTHA_V51_DESIGN.md", "Typography, layout and motion decisions"), ("AASTHA_V51_IMAGE_REQUIREMENTS.md", "Image permissions and remaining material"), ("verification.json", "Browser/axe/touch/keyboard/route evidence"), ("technical-verification.json", "Exact tests, source SHA and matched Lighthouse"), ("independent-review.md", "Independent review and corrections"), ("source.patch", "Exact source changes"), ("git-checkpoint.json", "Branch and preservation checkpoint"), ("hallmark-report.txt", "Hallmark results and intentional compact spacing"), ("impeccable-detector.json", "Raw detector advisories")])
page = f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Aastha V5.1 editorial folio review</title><style>body{{margin:0;color:#32272b;background:#f8f4ed;font:16px/1.6 system-ui,sans-serif}}main{{max-width:1320px;padding:40px 5%;margin:auto}}h1{{font-size:clamp(32px,5vw,60px);line-height:1.1}}h2{{margin-top:64px}}p{{max-width:80ch}}a{{color:#722c46}}.grid{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:28px}}figure{{margin:0}}img{{width:100%;height:430px;object-fit:contain;object-position:top}}figcaption{{padding:10px 0}}video{{width:100%;max-height:800px}}code{{overflow-wrap:anywhere}}@media(max-width:700px){{.grid{{grid-template-columns:1fr}}img{{height:auto;max-height:800px}}}}</style><main>
<h1>The Aastha Editorial Folio</h1><p>V5.1 local composition refinement. Owner and creative-director approval pending. Cover, care-line and concern experience only.</p><p><a href="{checkpoint['preview']}">Open functioning V5.1</a> / <a href="{checkpoint['preserved_v5']}">Open preserved V5</a></p><code>{checkpoint['branch']} / {checkpoint['sha']}</code>
<h2>Before and after</h2><div class="grid">{comparison}</div><h2>Interaction</h2><video controls preload="metadata" src="v51-interaction.webm"></video><h2>The first experiences</h2><div class="grid">{states}</div><h2>Type and proposition studies</h2><p>Default candidate: upright Cormorant Garamond600 for short editorial/display text; Manrope for utility and clinical reading. Both were already self-hosted. The established “Dermatology, with clarity.” continues the owned concept and identifies the medical discipline. No public production copy was changed.</p><div class="grid">{studies}</div>
<h2>Review and verification</h2><p>The first render and correction shots are preserved in the first-pass folder. The reviewed correction connects portrait and caption, removes the blank scroll reserve, omits non-differentiating CMS boilerplate and tightens mobile results. Mobile LCP remains an open release issue; see matched measurements rather than treating this review as release approval.</p><ul>{links}</ul><p>This folder works offline for screenshots and recording. The interactive preview needs the existing repository and loopback CMS server. No databases, runtime media, credentials or private records are included.</p></main></html>'''
(OUT / "index.html").write_text(page, encoding="utf-8")
archive = ROOT / "audit-artifacts/v51-review.zip"
with ZipFile(archive, "w", ZIP_DEFLATED) as bundle:
    for source in OUT.rglob("*"):
        if source.is_file() and "recordings" not in source.parts:
            bundle.write(source, "v51-review/" + source.relative_to(OUT).as_posix())
print(f"Review: {OUT / 'index.html'}\nArchive: {archive}")
