"""Small offline review, existing captures only; no databases, secrets or masters."""
from pathlib import Path
import hashlib, html, json, shutil, subprocess, zipfile
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'audit-artifacts/release-consolidation-2026-11-18'
BASE='1c5b333b9393b473e0ce9a7cd6dd14aabbb02e28'

def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
 folder=OUT/('review-'+checkpoint[:12]);assert not folder.exists();folder.mkdir()
 (folder/'screens').mkdir();(folder/'evidence').mkdir();(folder/'documents').mkdir();(folder/'source').mkdir()
 (folder/'recordings').mkdir()
 for p in (ROOT/'docs/release-consolidation').glob('*.md'):shutil.copy2(p,folder/'documents'/p.name)
 for p in ['rehearse_studio_v4_release.py','run_studio_v4_local_rehearsal.py','verify_studio_v4_local_cutover.cjs','studio_v4_consolidated_review_settings.py','package_studio_v4_consolidation.py']:
  shutil.copy2(ROOT/'tools'/p,folder/'source'/p)
 for p in ['signals.py','test_fixture_profile_restore.py']:
  shutil.copy2(ROOT/'home'/p,folder/'source'/p)
 evidence=['cutover-rollback.json','configuration-guards.json','browser-cutover.json','postgres-loaded.json','local-verification.json','preservation.json','local-preview-check.json']
 for name in evidence:shutil.copy2(OUT/name,folder/'evidence'/name)
 for relative,name in [('search-readiness-2026-11-17/verification.json','accepted-search-verification.json'),
   ('search-readiness-2026-11-17/review-1c5b333b9393/performance-summary.json','accepted-performance-summary.json')]:
  shutil.copy2(ROOT/'audit-artifacts'/relative,folder/'evidence'/name)
 secondary='secondary-pages-2026-11-17/review-01b09c7cd78f/evidence/final-captures'
 specs=[
  ('Homepage','/','premium-visual-corrections/after/home','f3fe598; corrected panorama; private imagery rights/context pending'),
  ('Care Atlas','/#skin-atlas','cursor-recovery-atlas/after/acne','f63ba126; accepted six-specialty interaction; displayed imagery private'),
  ('Tactile Folio','/treatments/fractional-co2-laser/','folio-creative-correction/after/folio','b880f3b; corrected accepted reading-column interaction; H1 excluded'),
  ('Reading Room','/blog/post-acne-dark-marks/','reading-room-2026-11-17/review-c628259eb9c7/evidence/final-captures/opening','c628259; preferred private implementation; typographic cover retained'),
  ('Concerns','/conditions/','premium-visual-corrections/after/conditions','f3fe598; 53 labels; subsequent narrow-mobile clearance correction preserved'),
  ('Treatments','/treatments/','premium-visual-corrections/after/treatments','f3fe598; 52 destinations; private artwork clearance pending'),
  ('Physician','/dr-cheena-langer/',secondary+'/doctor','01b09c7; genuine approved portrait; qualification record reconciliation pending'),
  ('Karan Nagar','/locations/karan-nagar/',secondary+'/karan','01b09c7; schedules pending reception reconciliation; authentic branch photographs absent'),
  ('Paloura','/locations/paloura/',secondary+'/paloura','01b09c7; schedules pending reception reconciliation; authentic branch photographs absent'),
  ('Contact','/contact/',secondary+'/contact','01b09c7; preferred private implementation; branch facts/sign-off pending'),
  ('Search','/search/',secondary+'/search','01b09c7; search/recovery implementation; local noindex retained'),
  ('404 recovery','/not-a-published-page/',secondary+'/missing','01b09c7; actual 404 recovery, not a published destination'),
  ('Booking','/book-appointment/','release-consolidation-2026-11-18/release-default-booking','Current PostgreSQL release-default capture; Derma OFF; consent and single draft verified'),
 ]
 captures=[];sections=[]
 movies=[('Atlas mouse','cursor-recovery-atlas/atlas-mouse.mp4','f63ba126'),
   ('Atlas touch','cursor-recovery-atlas/atlas-touch.mp4','f63ba126'),
   ('Folio desktop drag','folio-creative-correction/desktop-drag.mp4','b880f3b'),
   ('Folio mobile sheet','folio-creative-correction/mobile-sheet.mp4','b880f3b'),
   ('Reading Room desktop','reading-room-2026-11-17/review-c628259eb9c7/recordings/desktop-reading-navigation.mp4','c628259'),
   ('Reading Room mobile','reading-room-2026-11-17/review-c628259eb9c7/recordings/mobile-reading-navigation.mp4','c628259'),
   ('Secondary desktop','secondary-pages-2026-11-17/review-01b09c7cd78f/recordings/desktop-secondary-journey.mp4','01b09c7'),
   ('Secondary mobile','secondary-pages-2026-11-17/review-01b09c7cd78f/recordings/mobile-secondary-journey.mp4','01b09c7')]
 movie_provenance=[];movie_links=[]
 for label,relative,source_checkpoint in movies:
  source=ROOT/'audit-artifacts'/relative;assert source.stat().st_size>1000
  target=folder/'recordings'/source.name;shutil.copy2(source,target)
  movie_provenance.append({'label':label,'original':relative,'sha256':sha(source),'checkpoint':source_checkpoint})
  movie_links.append(f'<li><a href="recordings/{target.name}">{html.escape(label)}</a> — existing accepted {source_checkpoint} recording</li>')
 (folder/'recording-provenance.json').write_text(json.dumps(movie_provenance,indent=2),encoding='utf-8')
 sections.append('<section><h2>Existing interaction recordings</h2><p>Reused evidence, with original checkpoint and hashes; these are not new recordings of this rehearsal.</p><ul>'+''.join(movie_links)+'</ul></section>')
 for i,(label,route,prefix,provenance) in enumerate(specs):
  pictures=[]
  for width in [1440,390]:
   source=ROOT/'audit-artifacts'/f'{prefix}-{width}.png';assert source.is_file(),source
   dest=folder/'screens'/f'{i+1}-{width}.webp'
   with Image.open(source) as im:
    im.thumbnail((1200,1900));im.convert('RGB').save(dest,'WEBP',quality=85)
   captures.append({'family':label,'width':width,'original':str(source.relative_to(ROOT)).replace('\\','/'),
      'originalSha256':sha(source),'reviewCopy':str(dest.relative_to(folder)).replace('\\','/'),
      'note':'Resized review copy; unchanged original screenshot remains in worktree','provenance':provenance})
   pictures.append(f'<figure><figcaption>Existing {width}px capture</figcaption><a href="screens/{dest.name}"><img loading="lazy" src="screens/{dest.name}" alt="{html.escape(label)} at {width}px"></a></figure>')
  sections.append(f'<section id="family-{i}"><h2>{html.escape(label)}</h2><p><a href="http://127.0.0.1:9023{html.escape(route,quote=True)}">Open current private local preview</a></p><p>{html.escape(provenance)}.</p><p><strong>Implemented and locally verified</strong> under source-bound private evidence. Final owner/CMS sign-off remains pending. Clinical and rights dependencies apply as listed. <strong>Public activation blocked.</strong></p><div class="screens">'+''.join(pictures)+'</div></section>')
 (folder/'capture-provenance.json').write_text(json.dumps(captures,indent=2),encoding='utf-8')
 document='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Aastha — consolidated private review</title><style>body{font:17px/1.6 system-ui;background:#f4f1e9;color:#18352e;margin:0}main{max-width:1160px;margin:auto;padding:32px 24px}a{color:#184c68;text-underline-offset:.2em}a:focus-visible{outline:3px solid #9d472f;outline-offset:5px}h1{font:clamp(2rem,5vw,4rem)/1.1 Georgia}h2{font:2rem Georgia}section{border-top:1px solid #a5aca4;margin-top:42px;padding-top:22px}.screens{display:flex;align-items:flex-start;gap:20px}figure{margin:0;flex:2;min-width:0}figure+figure{flex:1}img{width:100%;height:auto;display:block;border:1px solid #aaa}code{overflow-wrap:anywhere}.notice{border-left:5px solid #9d472f;padding-left:18px}li{margin:.5em 0}@media(max-width:600px){.screens{display:block}figure{margin:20px 0}main{padding:20px 16px}}@media(prefers-reduced-motion:reduce){*{scroll-behavior:auto}}</style><main><p>PRIVATE OWNER REVIEW · 18 November 2026</p><h1>One review. Clear boundaries.</h1><p>Consolidation checkpoint <code>CHECKPOINT</code>. Accepted application baseline <code>BASE</code>. Existing captures retain their original source checkpoints; they are not represented as newly photographed screens.</p><div class="notice"><p><strong>GO: next bounded private integration phase, subject to owner authorization. NO-GO: hosted cutover or public launch.</strong></p><p>The release-default V4 renderer is inherited and rollback works locally. The accepted cinematic/Atlas/Folio experience still uses separate loopback review gates. A V4 flag flip alone does not reproduce the preferred private experience. No approval or protected media gate has been changed.</p></div><h2>Evidence and decisions</h2><ul><li><a href="documents/COMPATIBILITY_AND_PREFLIGHT.md">Compatibility and repository-only deployment preflight</a></li><li><a href="documents/BLOCKERS_AND_NEXT_PHASE.md">Deduplicated blockers, permitted private work and exact next authorization</a></li><li><a href="documents/LOCAL_REHEARSAL.md">Fresh PostgreSQL cutover/rollback, scope and limitations</a></li><li><a href="evidence/cutover-rollback.json">Actual cutover/rollback results</a> · <a href="evidence/browser-cutover.json">One consented, intercepted WhatsApp draft</a></li><li><a href="evidence/configuration-guards.json">Fail-closed configuration checks</a> · <a href="evidence/preservation.json">Content/source/media preservation</a></li><li><a href="evidence/accepted-search-verification.json">Reused current baseline 77-release/19-held coverage evidence</a> · <a href="evidence/accepted-performance-summary.json">Reused performance results</a></li><li><a href="capture-provenance.json">Original screenshot hashes and source checkpoints</a> · <a href="source.patch">Exact consolidation patch</a></li></ul><p>Open this file directly for offline review; all image and evidence links are included. Local preview links need the existing worktree, sanitized fixture, dependencies and running loopback preview. They are not hosted links or a portable application installation. <a href="http://127.0.0.1:9021/">Release-default PostgreSQL preview</a> differs from the preferred private preview on port 9023.</p><p>Rejected G1/G2/H1 and rejected D placement are excluded. E2/F2 remain private selections, default OFF in production. No native browser zoom, physical-device, screen-reader, hosted recovery or public indexing certification is claimed.</p>SECTIONS</main></html>'''.replace('CHECKPOINT',checkpoint).replace('BASE',BASE).replace('SECTIONS',''.join(sections))
 (folder/'review.html').write_text(document,encoding='utf-8')
 patch=subprocess.check_output(['git','diff','--binary',BASE,checkpoint,'--','docs/release-consolidation','home/signals.py','home/test_fixture_profile_restore.py','tools/rehearse_studio_v4_release.py','tools/run_studio_v4_local_rehearsal.py','tools/verify_studio_v4_local_cutover.cjs','tools/studio_v4_consolidated_review_settings.py','tools/package_studio_v4_consolidation.py'],cwd=ROOT)
 (folder/'source.patch').write_bytes(patch)
 (folder/'README.txt').write_text('Open review.html offline. This is a small evidence handoff, not a complete executable site or production backup. Local preview ports: 9023 preferred private / 9021 release-default. Original screenshot provenance is explicit. No artwork masters, database export, credentials, private attachments or runtime binaries are included. Source patch baseline: '+BASE+'; consolidation checkpoint: '+checkpoint+'.\n',encoding='utf-8')
 manifest={str(p.relative_to(folder)).replace('\\','/'):sha(p) for p in folder.rglob('*') if p.is_file()}
 (folder/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
 archive=OUT/f'Aastha-Release-Consolidation-{checkpoint[:12]}.zip'
 with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  for p in folder.rglob('*'):
   if p.is_file():z.write(p,p.relative_to(folder))
 with zipfile.ZipFile(archive) as z:assert z.testzip() is None
 result={'checkpoint':checkpoint,'baseline':BASE,'review':str(folder/'review.html'),'zip':str(archive),'zipBytes':archive.stat().st_size,'zipSha256':sha(archive),'captureCount':len(captures)}
 (OUT/'package-result.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result,indent=2))

if __name__=='__main__':main()
