"""Portable public evidence only; excluded runtime DB/media and raw recordings."""
import hashlib,html,json,re,shutil,subprocess
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'audit-artifacts/flagship-enrichment-review'
def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT,text=True,encoding='utf8').strip()
def main():
    sha=git('rev-parse','HEAD')
    report=json.loads((OUT/'verification.json').read_text(encoding='utf8'))
    assert report['status']=='complete' and report['sourceSha']==sha and not report['dirty']
    tests=[]
    for mode in ['legacy','v37']:
        file=ROOT/f'audit-artifacts/enrichment-tests-{mode}.log'
        log=file.read_text(encoding='utf-8-sig',errors='replace');assert sha in log and re.search(r'^OK\s*$',log,re.M)
        tests.append({'mode':mode,'count':int(re.search(r'Ran (\d+) tests',log)[1]),'sourceSha':sha});shutil.copyfile(file,OUT/file.name)
    for p in (ROOT/'docs').glob('AASTHA_FLAGSHIP_ENRICHMENT*.md'):shutil.copyfile(p,OUT/p.name)
    shutil.copyfile(ROOT/'home/static/fonts/OFL-LICENSES.txt',OUT/'font-licences.txt')
    (OUT/'source.patch').write_text(git('diff','--binary','7f1d4e4','HEAD','--','home','frontend','tools','docs'),encoding='utf8')
    checkpoint={'branch':git('branch','--show-current'),'sha':sha,'foundation':'7f1d4e49f8192909d9fac5d5b57c7c7643308431','trackedClean':not bool(git('diff','--name-only')),'deployed':False}
    (OUT/'git-checkpoint.json').write_text(json.dumps(checkpoint,indent=2),encoding='utf8')
    measured=[]
    for p in sorted(OUT.glob('lh-*.report.json')):
        d=json.loads(p.read_text(encoding='utf8'));a=d['audits'];measured.append({'run':p.stem,'lcpMs':a['largest-contentful-paint']['numericValue'],'cls':a['cumulative-layout-shift']['numericValue'],'tbtMs':a['total-blocking-time']['numericValue']})
    assert len(measured)==6
    (OUT/'technical-results.json').write_text(json.dumps({'sourceSha':sha,'tests':tests,'lighthouse':measured,'note':'Local lab, not field INP or production acceptance'},indent=2),encoding='utf8')
    rows='\n'.join(f"| {m['run']} | {m['lcpMs']/1000:.2f}s | {m['cls']:.3f} | {m['tbtMs']:.0f}ms |" for m in measured)
    (OUT/'performance.md').write_text('# Matched local performance\n\nSame compressed server and default Lighthouse simulated mobile; baseline-rich-rich-baseline order. Earlier 1.67–2.04s runs are historical evidence, not a controlled current baseline.\n\n| Run | LCP | CLS | TBT |\n| --- | --- | --- | --- |\n'+rows+'\n\nField INP is unmeasured. No indexing was enabled to improve local SEO scores. The additive rich module uses existing Motion; no animation dependency was installed. Below-fold photos remain lazy. See lab JSON for resource, frame and long-task observations.\n',encoding='utf8')
    names=['foundation-cover','desktop-cover','foundation-full','desktop-full','mobile-full','desktop-folio-phase-1','desktop-folio-phase-2','desktop-folio-phase-3','desktop-folio-phase-4','mobile-folio','desktop-scope','desktop-journal','mobile-small-cover','reduced-motion','no-js-mobile']
    figures=''.join(f'<figure><a href="{n}.png"><img loading="lazy" src="{n}.png" alt="{n.replace("-"," ")}"></a><figcaption>{n.replace("-"," ")}</figcaption></figure>' for n in names)
    videos=''.join(f'<figure><video controls preload="metadata" src="{n}.webm"></video><figcaption>{n.replace("-"," ")}</figcaption></figure>' for n in ['descending-desktop','descending-mobile','desktop-walkthrough','mobile-walkthrough'])
    links=''.join(f'<li><a href="{p.name}">{html.escape(p.name)}</a></li>' for p in sorted(OUT.iterdir()) if p.suffix in {'.md','.json','.log','.txt','.patch'} and p.name!='checksums.json')
    page=f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Aastha Signature Edition review</title><style>body{{background:#f6f0e8;color:#30262a;margin:0;font:16px/1.6 system-ui}}main{{max-width:1300px;padding:40px 5%;margin:auto}}h1{{font-size:clamp(36px,6vw,78px);line-height:1.1;color:#762844}}a{{color:#762844}}.grid{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:32px}}figure{{margin:0;min-width:0}}img{{width:100%;height:560px;object-fit:contain;object-position:top}}video{{width:100%;max-height:780px}}figcaption{{padding:12px}}code{{overflow-wrap:anywhere}}@media(max-width:700px){{.grid{{grid-template-columns:1fr}}}}</style><main><h1>The Signature Edition.</h1><p>The complete flagship enriched with a descending folio, six additional photographic sources, richer chapter compositions and a shared control vocabulary.</p><p><a href="http://127.0.0.1:8013/?prototype=flagship-rich">Open enrichment</a> / <a href="http://127.0.0.1:8013/?prototype=flagship">Compare approved foundation</a></p><code>{checkpoint['branch']} / {sha}</code><h2>Compare and inspect</h2><div class="grid">{figures}</div><h2>Watch the choreography</h2><div class="grid">{videos}</div><h2>Image roles and rights</h2><a href="asset-contact-sheet.jpg"><img src="asset-contact-sheet.jpg" alt="Six sourced illustrative photographs"></a><h2>Design and verification</h2><ul>{links}</ul><p>Genuine branch/environment photography and fuller approved physician background remain owner inputs. This isolated candidate has not been pushed or deployed. Open this index offline to inspect screenshots, videos and reports; the interactive CMS requires the existing local repository.</p></main></html>'''
    (OUT/'index.html').write_text(page,encoding='utf8')
    files=[p for p in OUT.iterdir() if p.is_file() and p.suffix in {'.png','.jpg','.webm','.md','.json','.html','.txt','.log','.patch'} and p.name!='checksums.json']
    hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files};(OUT/'checksums.json').write_text(json.dumps(hashes,indent=2),encoding='utf8');files.append(OUT/'checksums.json')
    archive=ROOT/'audit-artifacts/flagship-enrichment-review.zip'
    with ZipFile(archive,'w',ZIP_DEFLATED) as z:
        for p in files:z.write(p,'flagship-enrichment-review/'+p.name)
    with ZipFile(archive) as z:assert z.testzip() is None
    print(archive,archive.stat().st_size,hashlib.sha256(archive.read_bytes()).hexdigest())
if __name__=='__main__':main()
