"""Seal an allowlisted, offline review; never include databases/runtime media."""
import hashlib
import html
import json
import re
import shutil
import subprocess
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "audit-artifacts/flagship-review"
BASE = "a67ae55e67fc147a1098ccc98064f115ff2f04ec"


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True, encoding="utf-8").strip()


def write(name, value):
    (OUT / name).write_text(json.dumps(value, indent=2), encoding="utf-8")


def copy(source, target):
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)


def figure(file, label):
    return f'<figure><a href="{file}" target="_blank"><img loading="lazy" src="{file}" alt="{html.escape(label)}"></a><figcaption>{html.escape(label)}</figcaption></figure>'


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    checkpoint = {"branch": git("branch", "--show-current"), "sha": git("rev-parse", "HEAD"), "base": BASE,
                  "trackedUncommitted": git("diff", "--name-only"), "preview": "http://127.0.0.1:8011/?prototype=flagship",
                  "review": "http://127.0.0.1:8012/", "deployed": False, "safetyBackup": "C:/Projects/aastha-flagship-safety-20261101"}
    write("git-checkpoint.json", checkpoint)
    (OUT / "source.patch").write_text(git("diff", "--binary", BASE, "HEAD", "--", "home", "frontend", "aastha_cms", "tools", "docs", ".impeccable/config.json"), encoding="utf-8")
    for source in (ROOT / "docs").glob("*FLAGSHIP*.md"):
        copy(source, OUT / source.name)
    copy(ROOT / "docs/aastha-flagship-design.json", OUT / "aastha-flagship-design.json")
    copy(ROOT / "home/static/fonts/OFL-LICENSES.txt", OUT / "font-licences.txt")
    for source in (ROOT / "home/static/images/flagship").glob("*.json"):
        copy(source, OUT / "image-provenance" / source.name)
    before = {
        "concept-desktop.png": "capture-baselines/concept-preview-desktop-full.png",
        "concept-mobile.png": "capture-baselines/concept-preview-mobile-full.png",
        "concept-cover.png": "v51-review/before/original-concept.png",
        "v51-desktop.png": "v51-review/desktop-1440x900-full.png",
        "v51-mobile.png": "v51-review/mobile-390x844-full.png",
        "v51-cover.png": "v51-review/desktop-1440x900-cover.png",
        "living-skin-cover.png": "living-skin/living-skin-desktop-1440x900-cover.png",
        "niro-reference.png": "references/niro-desktop-opening.png",
    }
    for name, source in before.items():
        copy(ROOT / "audit-artifacts" / source, OUT / "before" / name)
    test_results = []
    for label in ["legacy", "v37"]:
        source = ROOT / f"audit-artifacts/flagship-tests-{label}.log"
        log = source.read_text(encoding="utf-8", errors="replace")
        match = re.search(r"Ran (\d+) tests in ([\d.]+)s", log)
        passed = bool(match and re.search(r"^OK\s*$", log, re.M))
        exact = f"Source SHA: {checkpoint['sha']}" in log
        test_results.append({"mode": label, "count": int(match[1]) if match else None, "seconds": float(match[2]) if match else None, "passed": passed, "exactSha": exact, "log": source.name})
        copy(source, OUT / source.name)
    measurements = []
    for source in sorted(OUT.glob("lh-*.report.json")):
        data = json.loads(source.read_text(encoding="utf-8"))
        measurements.append({"name": source.stem, "lcpMs": data["audits"]["largest-contentful-paint"]["numericValue"],
                             "cls": data["audits"]["cumulative-layout-shift"]["numericValue"],
                             "tbtMs": data["audits"]["total-blocking-time"]["numericValue"],
                             "scores": {k:v["score"] for k,v in data["categories"].items()}, "fetchTime": data["fetchTime"],
                             "conditions": data["configSettings"]["throttling"], "lighthouseVersion": data["lighthouseVersion"]})
    browser = json.loads((OUT / "verification.json").read_text(encoding="utf-8"))
    technical = {"sourceSha": checkpoint["sha"], "tests": test_results, "browserStatus": browser["status"], "browserExactSha": browser["sourceSha"] == checkpoint["sha"] and not browser["trackedSourceDirty"],
                 "lighthouse": measurements, "scope": "Isolated local review, not a production release audit"}
    write("technical-verification.json", technical)
    rows = "\n".join(f"| {x['name'].replace('.report','')} | {x['lcpMs']/1000:.2f}s | {x['cls']:.3f} | {x['tbtMs']:.0f}ms |" for x in measurements)
    performance = f"""# Flagship motion and performance evidence

Source: `{checkpoint['sha']}`. Same isolated loopback WSGI server, strict hashed/compressed assets for both variants. Two cold simulated-mobile runs per variant in A-B-B-A order; one desktop run each. The old V5.1 development-server result (~4.80s mobile LCP) used a different delivery setup and is not a matched speed-up baseline. See Lighthouse JSON for versions, network/CPU throttling and fetch times.

| Run | LCP | CLS | TBT |
| --- | --- | --- | --- |
{rows}

Local lab results do not establish field INP or production readiness. SEO scores reflect intentionally noindex, loopback canonicals and local review links; public indexing was not enabled. `interaction-performance.json` records unthrottled Event Timing samples, long tasks, frame intervals, network transfer, image choices and JS heap before/after the journey. Synthetic Event Timing is explicitly not field INP. Memory deltas are observations, not a leak claim.

The existing Motion runtime drives compositor transforms/opacity and native scroll progress. The H1/doctor portrait paint immediately; a 480ms supporting entrance, 42s marquee, coordinated 240ms selector transitions and 220ms care-label changes provide distinct authored moments. The treatment rail uses native touch/wheel/keyboard scrolling and click-safe mouse dragging. Its photo emphasis is gated to moving pointer interaction; keyboard and pause settle instantly. Global pause keeps scene height; OS reduced motion removes pinning and continuous motion. No new animation dependency or React runtime is loaded on this prototype.

Below-fold photos remain lazy in the product. Screenshot scripts eagerly load/decode them only for complete evidence. The prototype reuses approved portrait renditions and nine responsive illustrative WebPs; image/font licences and hashes are included. The complete physician CV, branch photography and real-room doctor session remain owner-supplied production inputs.
"""
    (OUT / "performance-report.md").write_text(performance, encoding="utf-8")
    comparison = "".join(figure(file,label) for file,label in [("before/concept-desktop.png","Original concept / desktop"),("before/v51-desktop.png","V5.1 / desktop"),("desktop-full.png","Flagship / desktop"),("before/concept-mobile.png","Original concept / mobile"),("before/v51-mobile.png","V5.1 / mobile"),("mobile-full.png","Flagship / mobile")])
    videos = "".join(f'<figure><video controls preload="metadata" src="{name}.webm"></video><figcaption>{label}</figcaption></figure>' for name,label in [("desktop-walkthrough","Complete desktop journey"),("mobile-walkthrough","Complete mobile journey"),("hero-marquee-demo","Hero and marquee"),("atlas-demo","Interactive skin atlas"),("exhibition-demo","Treatment exhibition"),("care-demo","Five-stage care story")])
    states = "".join(figure(file,label) for file,label in [("desktop-cover.png","1440 × 900 cover"),("desktop-tall-cover.png","1440 × 1000 cover"),("tablet-cover.png","768 × 1024"),("mobile-cover.png","390 × 844"),("mobile-small-cover.png","360 × 800"),("desktop-marquee.png","Cover to wine marquee"),("desktop-atlas-hair.png","Atlas / hair selected"),("mobile-atlas-hair.png","Touch / selected concern"),("desktop-exhibition.png","Exhibition"),("desktop-doctor.png","Doctor monograph"),("desktop-care-stage-3.png","Care / stage 3"),("mobile-care-stage-4.png","Care / mobile stage 4"),("desktop-clinics-paloura.png","Paloura selection"),("mobile-consultation.png","Mobile consultation close"),("reduced-motion.png","Reduced motion"),("no-javascript-mobile.png","No JavaScript / all content accessible")])
    files = ["finish-review.md","motion-review.md","visual-corrections.md","content-source-inventory.json","AASTHA_FLAGSHIP_STORYBOARD.md","AASTHA_FLAGSHIP_DESIGN.md","AASTHA_FLAGSHIP_IMAGE_PROVENANCE.md","font-licences.txt","performance-report.md","interaction-performance.json","verification.json","technical-verification.json","hallmark-report.txt","impeccable-detector.json","git-checkpoint.json","source.patch"]
    links = "".join(f'<li><a href="{file}">{file}</a></li>' for file in files)
    page = f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Aastha — The Living Editorial / flagship review</title>
<style>body{{margin:0;background:#f6f0e8;color:#30262a;font:16px/1.6 system-ui,sans-serif}}main{{max-width:1380px;margin:auto;padding:40px 5% 100px}}h1{{font-size:clamp(34px,5vw,72px);line-height:1.05;max-width:18ch;font-weight:500;color:#762844}}h2{{font-size:32px;font-weight:500;margin-top:64px}}p{{max-width:80ch}}a{{color:#762844;text-underline-offset:4px}}.grid{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:32px}}.compare{{grid-template-columns:repeat(3,minmax(0,1fr))}}figure{{margin:0;min-width:0}}img{{width:100%;height:520px;object-fit:contain;object-position:top;background:#eaded3}}video{{width:100%;max-height:780px;background:#4d1830}}figcaption{{padding:10px 0}}code,li{{overflow-wrap:anywhere}}@media(max-width:750px){{.grid,.compare{{grid-template-columns:1fr}}img{{height:auto;max-height:900px}}}}</style><main>
<p>Aastha Skin &amp; Dermato-Cosmetic Centre / private local review</p><h1>The Living Editorial.</h1><p>A complete ten-chapter homepage: authentic doctor portrait, wine marquee, concern atlas, treatment exhibition, doctor monograph, care narrative, practice scope, journal, two clinics and consultation. Owner approval remains pending.</p><p><a href="{checkpoint['preview']}">Open interactive flagship</a> · <a href="http://127.0.0.1:8011/?prototype=v5-1">Open preserved V5.1</a></p><code>{checkpoint['branch']} / {checkpoint['sha']}</code>
<h2>Compare the full journey</h2><p>Open each image for full resolution. Original concept evidence was captured before this build; the new screenshots show the final local source. Blank reserve beneath the atlas in a full-page capture is the sticky scroll stage; the walkthrough shows its reading progression.</p><div class="grid compare">{comparison}</div>
<h2>Watch the interactions</h2><div class="grid">{videos}</div><h2>Inspect the composition and states</h2><div class="grid">{states}</div>
<h2>Design critique and verification</h2><p>Two focused review corrections: keep mobile physician credentials entirely on wine, and make exhibition emphasis instant for keyboard and global pause. Fresh full-page evidence was repaired by visiting chapters and decoding lazy media. Three illustrative photographic sources are licensed and disclosed; genuine clinic photography and fuller verified CV material remain production inputs.</p><ul>{links}</ul>
<p>This directory works offline for screenshots, recordings and reports. The interactive CMS preview requires this repository and the loopback review server. No database, runtime media directory, patient records, secrets or hosting credentials are included. No push or deployment occurred.</p></main></html>'''
    (OUT / "index.html").write_text(page, encoding="utf-8")
    allowed = [p for p in OUT.iterdir() if p.is_file() and p.suffix in {".png", ".webm", ".json", ".md", ".html", ".txt", ".log", ".patch"}]
    allowed += [p for folder in [OUT / "before", OUT / "image-provenance"] for p in folder.iterdir() if p.is_file()]
    required = [OUT / name for name in files] + [OUT / (name+".webm") for name in ["desktop-walkthrough","mobile-walkthrough","hero-marquee-demo","atlas-demo","exhibition-demo","care-demo"]]
    missing = [str(p) for p in required if not p.exists()]
    if missing:
        raise RuntimeError(f"Incomplete review: {missing}")
    if not all(t["passed"] and t["exactSha"] for t in test_results) or browser["status"] != "complete" or not technical["browserExactSha"]:
        raise RuntimeError("Refusing to seal a review without complete exact-SHA verification")
    lighthouse_run = json.loads((OUT / "lighthouse-run.json").read_text(encoding="utf-8-sig"))
    if len(measurements) != 6 or lighthouse_run["sourceSha"] != checkpoint["sha"] or lighthouse_run["trackedDirty"]:
        raise RuntimeError("Refusing to seal without six matched final-SHA Lighthouse runs")
    hashes = {p.relative_to(OUT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(allowed) if p.name != "checksums.json"}
    write("checksums.json", hashes)
    allowed = [p for p in allowed if p.name != "checksums.json"] + [OUT / "checksums.json"]
    archive = ROOT / "audit-artifacts/flagship-review.zip"
    with ZipFile(archive, "w", ZIP_DEFLATED) as bundle:
        for source in allowed:
            bundle.write(source, "flagship-review/" + source.relative_to(OUT).as_posix())
    with ZipFile(archive) as bundle:
        assert bundle.testzip() is None
    print(f"Review: {OUT / 'index.html'}\nZIP: {archive}\nFiles: {len(allowed)}\nSHA256: {hashlib.sha256(archive.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
