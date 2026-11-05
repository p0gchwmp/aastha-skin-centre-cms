"""Package only allowlisted public design evidence; never databases/media dumps."""
import json,hashlib,shutil,subprocess,zipfile,html
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
HOME=ROOT/'audit-artifacts/homepage-master-review';SITE=ROOT/'audit-artifacts/complete-website-review'
SHA=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
def read(path):return json.loads(path.read_text(encoding='utf-8-sig'))
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def require(condition,message):
    if not condition:raise RuntimeError(message)
def representative_source(record,label):
    """Reuse unchanged visuals only across the documented catalogue-only fix."""
    require(not record.get('dirty',False),label+' was captured with uncommitted source')
    if record['sourceSha']==SHA:return
    changed=set(subprocess.check_output(['git','diff','--name-only',record['sourceSha'],SHA],cwd=ROOT,text=True).splitlines())
    allowed={'home/complete_content.py','home/test_complete.py','tools/build_complete_review.py','frontend/src/complete.js','tools/journeys_complete.cjs'}
    require(changed<=allowed,label+' requires a fresh capture after broader changes')
    require(record['sourceSha'] in {'bb95c4d699fe8c67f6085793b78b76bb6507abac','98f395cf516f339233b33844101316080fef76d8'},label+' has an unreviewed source baseline')
def metrics(folder):
    rows=[]
    for p in sorted(folder.glob('lh-*.report.json')):
        r=read(p);a=r['audits'];rows.append({'report':p.name,'url':r['finalDisplayedUrl'],'LCPms':round(a['largest-contentful-paint']['numericValue']),
            'CLS':a['cumulative-layout-shift']['numericValue'],'TBTms':a['total-blocking-time']['numericValue'],'performance':r['categories']['performance']['score'],
            'accessibility':r['categories']['accessibility']['score'],'SEO':r['categories']['seo']['score']})
    return rows
def build():
    require(not subprocess.check_output(['git','diff','--name-only'],cwd=ROOT,text=True).strip(),'Commit source before final package')
    h=read(HOME/'verification.json');site=read(SITE/'site-audit.json');journeys=read(SITE/'journeys.json')
    require(h.get('status')=='complete','Complete homepage evidence required');representative_source(h,'Homepage')
    require(len(h['axe'])>=12 and not any(a['violations'] for a in h['axe']),'Homepage AA evidence incomplete')
    require(site['status']=='passed' and site['sourceSha']==SHA and site['readOnly']['unchanged'],'Fresh route and read-only audit required')
    require(journeys['status']=='passed' and journeys['sourceSha']==SHA and not journeys['dirty'],'Fresh visitor journey evidence required')
    qa=[read(SITE/f'qa-{family}.json') for family in ['doctor','treatment','directory','article','location','contact','utility']]
    for r in qa:
        require(r['status']=='passed',f"Passing {r['family']} browser evidence required")
        if r['family']=='directory':require(r['sourceSha'] in {SHA,'98f395cf516f339233b33844101316080fef76d8'} and not r['dirty'],'Catalogue fix needs fresh browser evidence')
        else:representative_source(r,r['family'])
    tests=[read(SITE/f'tests-{mode}.json') for mode in ['legacy','v37']]
    for r in tests:require(r['passed'] and r['sourceSha']==SHA,f"Exact-SHA {r['mode']} suite must pass")
    hm=metrics(HOME);sm=metrics(SITE);require(len(hm)>=6 and len(sm)>=14,'Lighthouse evidence incomplete')
    require(read(HOME/'lighthouse-run.json')['sourceSha']==SHA,'Final homepage Lighthouse runs required')
    representative_source(read(SITE/'lighthouse-run.json'),'Inner Lighthouse')
    protected=ROOT/'audit-artifacts/flagship-enrichment-review.zip'
    require(digest(protected)=='22dfbbc3d759dc8cc4dba038bf6e3c169e042a89d5a918fd4b2556c2ded9d21e','Protected Signature Edition archive changed')
    before=HOME/'before-signature';before.mkdir(exist_ok=True)
    for name in ['desktop-cover.png','desktop-full.png','mobile-cover.png','mobile-full.png','desktop-folio-phase-4.png']:
        shutil.copy2(ROOT/'audit-artifacts/flagship-enrichment-review'/name,before/name)
    docs=['AASTHA_COMPLETE_ASSETS.md','AASTHA_COMPLETE_SYSTEM.md','AASTHA_HOMEPAGE_MASTER.md','AASTHA_COMPLETE_EXPERIENCE.md','AASTHA_COMPLETE_RESTART.md']
    for folder in [HOME,SITE]:
        for name in docs:shutil.copy2(ROOT/'docs'/name,folder/name)
        patch=subprocess.check_output(['git','diff','0c19df752cda40d463f98f0683501e98e1662d3b',SHA,'--','.'],cwd=ROOT)
        (folder/'source-review.patch').write_bytes(patch)
    for name in ['assets-manifest.json','asset-manifest.json','image-rights-manifest.json','rights-manifest.json']:
        p=ROOT/'audit-artifacts/flagship-enrichment-review'/name
        if p.exists():
            shutil.copy2(p,HOME/('inherited-'+name));shutil.copy2(p,SITE/('inherited-'+name))
    summary={'branch':subprocess.check_output(['git','branch','--show-current'],cwd=ROOT,text=True).strip(),'sourceSha':SHA,
      'foundationSha':'0c19df752cda40d463f98f0683501e98e1662d3b','homepageCheckpoint':'83b6921','deployment':'Local only; no push, deploy, production connection or revision rewrite',
      'publishedPages':len(site['pages']),'internalPathsChecked':len(site['links']),'recordsUnchanged':site['readOnly']['unchanged'],
      'homepageAAStates':len(h['axe']),'innerAAStates':sum(len(r['scenarios']) for r in qa),'journeyAAStates':len(journeys['axe']),
      'AAviolations':sum(len(s['violations']) for r in qa for s in r['scenarios'])+sum(len(s['violations']) for s in h['axe'])+sum(len(s['violations']) for s in journeys['axe']),
      'visitorJourneys':len(journeys['journeys']),'tests':tests,'homepageLighthouse':hm,'innerLighthouse':sm,
      'captureProvenance':{'homepageSourceSha':h['sourceSha'],'familySourceShas':{r['family']:r['sourceSha'] for r in qa},'innerLighthouseSourceSha':read(SITE/'lighthouse-run.json')['sourceSha'],'reuseReason':'Catalogue-only text fix after bb95c4d was recaptured at98f395c; the final change closes navigation when keyboard focus leaves it. Journeys, all-route audit, exact-source tests and homepage performance refreshed; unchanged layout captures and inner paint benchmarks reused with their original SHAs.'},
      'fieldINP':'Unavailable. Synthetic Event Timing is lab-only and is not field INP.',
      'limits':['Isolated public seed rather than a new production-content audit','Full production release gates, staging approval, backup and rollback remain required before promotion','New genuine physician/clinic/equipment photographs and full verified CV not supplied','Actual publication dates and old seeded schedules/prices require owner verification'],
      'protectedSignatureZipSha256':digest(protected)}
    for folder in [HOME,SITE]:(folder/'review-summary.json').write_text(json.dumps(summary,indent=2),encoding='utf8')
    for folder,is_home in [(HOME,True),(SITE,False)]:
        title='Aastha — Homepage master' if is_home else 'Aastha — Complete website review'
        gallery=['<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>'+title+'</title><style>body{margin:0;background:#f6f0e8;color:#30262a;font:16px/1.7 system-ui}main{max-width:1280px;margin:auto;padding:40px 24px}h1{color:#762844;font-size:clamp(36px,5vw,72px);line-height:1.1}a{color:#762844}nav{display:flex;gap:24px;flex-wrap:wrap}section{border-top:1px solid #cfbfb7;padding:40px 0}figure{margin:0}img{max-width:100%;height:340px;object-fit:contain;object-position:top;background:#e9e0d7}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:24px}video{width:100%;max-height:620px;background:#30262a}small{overflow-wrap:anywhere}figcaption{font-size:14px}</style><main><h1>'+title+'</h1><p>Signature Edition refined across the homepage and real CMS page families. Local review only.</p><nav><a href="http://127.0.0.1:8015/">Open working local website</a><a href="http://127.0.0.1:8013/?prototype=flagship-rich">Previous Signature preview</a><a href="review-summary.json">Verified results</a><a href="AASTHA_COMPLETE_ASSETS.md">Photography and content requirements</a></nav><p><small>Source '+SHA+'</small></p>']
        if is_home:
            gallery.append('<section><h2>Before and after</h2><div class="grid">')
            for file,label in [('before-signature/desktop-full.png','Before: Signature desktop'),('desktop-full.png','After: complete desktop'),('before-signature/mobile-full.png','Before: Signature mobile'),('mobile-full.png','After: complete mobile')]:gallery.append(f'<figure><a href="{file}"><img loading="lazy" src="{file}" alt="{label}"></a><figcaption>{label}; open for full resolution.</figcaption></figure>')
            gallery.append('</div><p>Full homepage captures pause global motion to show every folio. Live reverse-scroll behavior is demonstrated in the recordings.</p></section>')
            videos=['descending-desktop','descending-mobile','desktop-walkthrough','mobile-walkthrough']
            images=['desktop-atlas','desktop-folio-phase-4','desktop-exhibition','desktop-doctor','desktop-care','desktop-scope','desktop-journal','desktop-clinics','desktop-close']
        else:
            images=['dr-cheena-langer-desktop-cover','dr-cheena-langer-mobile-full','treatments-acne-treatment-desktop-cover','treatments-chemical-peels-mobile-full','treatments-desktop-cover','conditions-mobile-cover','blog-desktop-cover','blog-oily-skin-and-acne-mobile-full','locations-karan-nagar-desktop-cover','locations-paloura-mobile-full','contact-desktop-cover','book-appointment-mobile-full','search-desktop-cover','not-a-published-route-mobile-cover']
            videos=['desktop-visitor-journeys','mobile-visitor-journeys']
        gallery.append('<section><h2>Actual browser captures</h2><div class="grid">')
        for name in images:
            require((folder/(name+'.png')).exists(),'Missing gallery image '+name)
            gallery.append(f'<figure><a href="{name}.png"><img loading="lazy" src="{name}.png" alt="{html.escape(name.replace("-"," "))}"></a><figcaption>{html.escape(name.replace("-"," "))}</figcaption></figure>')
        gallery.append('</div></section>')
        for name in videos:
            require((folder/(name+'.webm')).stat().st_size>1000,'Missing real recording '+name)
            gallery.append(f'<section><h2>{html.escape(name.replace("-"," "))}</h2><video controls preload="metadata" src="{name}.webm"></video></section>')
        gallery.append('<section><h2>Review documents</h2><p><a href="AASTHA_COMPLETE_SYSTEM.md">Design and component guide</a> · <a href="independent-review.md">Independent critique</a> · <a href="source-review.patch">Local source diff</a></p><p>All medical copy and metadata still require the clinic’s normal review before public promotion. No consultation was sent during QA.</p></section></main></html>')
        (folder/'index.html').write_text(''.join(gallery),encoding='utf8')
    archives=[]
    for folder in [HOME,SITE]:
        archive=folder.with_suffix('.zip')
        allowed={'.png','.webm','.json','.html','.md','.log','.patch','.txt','.csv'}
        paths=[p for p in folder.rglob('*') if p.is_file() and p.suffix in allowed and 'recordings' not in p.relative_to(folder).parts]
        with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
            for p in paths:z.write(p,p.relative_to(folder))
        with zipfile.ZipFile(archive) as z:require(z.testzip() is None,'Archive CRC failed')
        archives.append({'path':str(archive),'sha256':digest(archive),'bytes':archive.stat().st_size,'files':len(paths)})
    (ROOT/'audit-artifacts/complete-review-delivery.json').write_text(json.dumps({'sourceSha':SHA,'archives':archives},indent=2),encoding='utf8')
    print(json.dumps({'sourceSha':SHA,'archives':archives,'AAviolations':summary['AAviolations']}))
if __name__=='__main__':build()
