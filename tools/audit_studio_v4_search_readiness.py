"""Read-only release coverage, metadata, graph, links and answer evidence."""
import os,sys,json,csv,hashlib,copy,subprocess,re
from pathlib import Path
from collections import Counter,defaultdict,deque
from urllib.parse import urlsplit,urljoin,unquote
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
os.environ.pop('DATABASE_URL',None);os.environ['DJANGO_SETTINGS_MODULE']='tools.studio_v4_selected_articles_settings'
import django
django.setup()
from django.conf import settings
from django.test import Client,override_settings
from wagtail.models import Page,Site,Revision
from home.models import ExactPageLayout
from bs4 import BeautifulSoup
PUBLIC='https://www.aasthaskincentre.in';HOST='www.aasthaskincentre.in'
OUT=ROOT/'audit-artifacts/search-readiness-2026-11-17'
def digest(text):return hashlib.sha256(text.encode()).hexdigest()
def csvwrite(p,rows):
 keys=list(dict.fromkeys(k for r in rows for k in r))
 with p.open('w',encoding='utf-8-sig',newline='')as f:
  w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows({k:json.dumps(v,ensure_ascii=False)if isinstance(v,(list,dict))else v for k,v in row.items()}for row in rows)
def inspect(response,page=None):
 s=BeautifulSoup(response.content,'html.parser');main=s.select_one('main')or s
 graphs=[];errors=[]
 for n in s.select('script[type="application/ld+json"]'):
  try:
   d=json.loads(n.get_text());graphs.extend(d.get('@graph',[d])if isinstance(d,dict)else d)
  except ValueError as e:errors.append(str(e))
 def meta(name):return[n.get('content','')for n in s.select(name)]
 ids=[n['id']for n in s.select('[id]')]
 article=s.select_one('article.st-prose')
 return {'status':response.status_code,'title':s.title.get_text(strip=True)if s.title else'', 'description':meta('meta[name=description]'),'canonical':[n.get('href')for n in s.select('link[rel=canonical]')],'robots':meta('meta[name=robots]'),'robotsHeader':response.get('X-Robots-Tag',''),'ogTitle':meta('meta[property="og:title"]'),'ogDescription':meta('meta[property="og:description"]'),'ogUrl':meta('meta[property="og:url"]'),'ogImage':meta('meta[property="og:image"]'),'h1':[n.get_text(' ',strip=True)for n in main.select('h1')],'headings':[{'id':n.get('id'),'level':n.name,'text':n.get_text(' ',strip=True)}for n in main.select('h2,h3,summary')],'graph':graphs,'jsonErrors':errors,'duplicateEntityIds':[k for k,n in Counter(g.get('@id')for g in graphs if g.get('@id')).items()if n>1],'duplicateHtmlIds':[k for k,n in Counter(ids).items()if n>1],'ids':ids,'links':[{'href':a['href'],'text':a.get_text(' ',strip=True)}for a in s.select('a[href]')],'mainLinks':[a['href']for a in main.select('a[href]')],'mainHash':digest(str(main)),'articleHash':digest(str(article))if article else None,'paragraphCount':len(article.select('p'))if article else 0,'faqCount':len(main.select('details')),'visibleByline':[n.get_text(' ',strip=True)for n in main.select('.v4-reading-byline,.st-reviewer')],'directory':[{'label':a.get_text(' ',strip=True),'href':a['href']}for a in main.select('[data-v4-directory-entry] h3 a')],'text':main.get_text(' ',strip=True)}
def main():
    phase=sys.argv[1]if len(sys.argv)>1 else'before';out=OUT/phase;out.mkdir(parents=True,exist_ok=False)
    assert settings.DATABASES['default']['ENGINE']=='django.db.backends.sqlite3'and'page-artwork-studies'in str(settings.DATABASES['default']['NAME'])
    count=Revision.objects.count();pages=list(Page.objects.live().public().filter(depth__gt=1).specific());pages=[p for p in pages if p.url];site=Site.objects.get(is_default_site=True);virtual=copy.copy(site);virtual.hostname=HOST;virtual.port=443
    source= json.loads((ROOT/'audit-artifacts/completion-batch-3/crawl-cache.json').read_text(encoding='utf-8'))
    source_rows=json.loads((ROOT/'audit-artifacts/completion-batch-3/source-to-v4.json').read_text(encoding='utf-8'))
    rendered={};local={};inventory=[];client=Client(HTTP_HOST=HOST);localclient=Client(HTTP_HOST='localhost')
    with override_settings(ALLOWED_HOSTS=[HOST,'localhost','testserver','aastha-skin-centre-cms.onrender.com'],PUBLIC_SITE_URL=PUBLIC,PUBLIC_SITE_HOST=HOST),patch.object(Site,'find_for_request',return_value=virtual):
        for p in pages:
            route=urlsplit(p.url).path;held=route.startswith('/areas/');r=client.get(route,secure=True);rendered[route]=inspect(r,p)
            if route in ['/', '/blog/post-acne-dark-marks/','/dr-cheena-langer/','/treatments/eczema-treatment/']:local[route]=inspect(localclient.get(route),p)
            article=rendered[route];prior=next((r for r in source_rows if r['path']==route),{})
            inventory.append({'route':route,'id':p.pk,'model':type(p).__name__,'title':p.title,'live':p.live,'noindex':getattr(p,'noindex',False),'hiddenFromSearch':getattr(p,'hide_from_internal_search',False),'disposition':'HELD AREA'if held else'RELEASE','originalSourcePresent':route in source.get('pages',{}),'priorMappingStatus':prior.get('status',''),'exactLayout':ExactPageLayout.objects.filter(path=route,enabled=True).exists(),'author':getattr(getattr(p,'author',None),'name',''),'reviewer':getattr(getattr(p,'reviewed_by',None),'name',''),'medicalReviewDate':str(getattr(p,'medical_review_date','')or''),'publishedDate':str(getattr(p,'published_date','')or''),'lastPublishedAt':str(getattr(p,'last_published_at','')or''),'status':r.status_code,'headingCount':len(article['headings']),'paragraphCount':article['paragraphCount'],'faqCount':article['faqCount']})
        extras={route:inspect(client.get(route,secure=True))for route in ['/search/','/search/?query=acne','/search/?query=zzzznomatchingpage','/not-a-published-page/']}
        sitemap=client.get('/sitemap.xml',secure=True);(out/'sitemap.xml').write_bytes(sitemap.content)
        sitemap_urls=[n.get_text()for n in BeautifulSoup(sitemap.content,'xml').select('url>loc')]
        robots=client.get('/robots.txt',secure=True).content.decode();(out/'robots-public.txt').write_text(robots)
        private_probes={route:client.get(route,secure=True).status_code for route in ['/__co2-artwork/original.png?review=1','/__psoriasis-artwork/original.png?review=1','/__cystic-artwork/original.png?review=1','/__eruptions-artwork/original.png?review=1']}
        assert set(private_probes.values())=={404}
        with override_settings(PUBLIC_SITE_HOST='aastha-skin-centre-cms.onrender.com',PUBLIC_SITE_URL='https://aastha-skin-centre-cms.onrender.com'):
            stage=Client(HTTP_HOST='aastha-skin-centre-cms.onrender.com');stage_robots=stage.get('/robots.txt',secure=True).content.decode();(out/'robots-render-misconfiguration-probe.txt').write_text(stage_robots)
    release={r for r in rendered if not r.startswith('/areas/')};held=set(rendered)-release
    broken=[];anchors=[];inbound=defaultdict(set);edges=defaultdict(set)
    for route,row in rendered.items():
        if route not in release:continue
        for a in row['links']:
            u=urlsplit(urljoin(PUBLIC+route,a['href']))
            if u.hostname not in {HOST,'aasthaskincentre.in','localhost','127.0.0.1'}:continue
            target=u.path or'/'
            if target in release:inbound[target].add(route);edges[route].add(target)
            if target not in rendered and target not in ['/search/','/robots.txt','/sitemap.xml']and not target.startswith(('/media/','/assets/','/static/','/documents/')):
                response=localclient.get(target);status=response.status_code
                if status>=400:broken.append({'from':route,'href':a['href'],'text':a['text'],'status':status})
            if u.fragment and target in rendered and unquote(u.fragment)not in rendered[target]['ids']:anchors.append({'from':route,'href':a['href'],'text':a['text']})
    reach={'/'};queue=deque(['/'])
    while queue:
        for t in edges[queue.popleft()]:
            if t not in reach:reach.add(t);queue.append(t)
    coverage=[]
    for row in inventory:
        r=row['route'];prior=source.get('pages',{}).get(r,{});current=rendered[r]
        coverage.append({**row,'sourceEvidence':'audit-artifacts/completion-batch-3/crawl-cache.json#pages'+r,'sourceStatus':prior.get('status'),'sourceTitle':prior.get('title',''),'currentTitle':current['title'],'inboundReleasePages':len(inbound[r]-{r}),'reachableFromHomepage':r in reach,'sitemapIncluded':r in {urlsplit(u).path for u in sitemap_urls},'sitemapPublicOriginMatch':PUBLIC+r in sitemap_urls,'coverage':'HELD — not a release gap'if r in held else'Existing published CMS destination','clinicalChanges':'NONE; substantive changes require clinician approval'})
    directory=[]
    for route in ['/conditions/','/treatments/']:
        originals=source.get('pages',{}).get(route,{}).get('directory_entries',[])
        for entry in originals:
            target=entry['destination'];matches=[a for a in rendered[route]['directory']if a['label']==entry['label']and urlsplit(a['href']).path==target]
            directory.append({'directory':route,'category':entry['group'],'label':entry['label'],'destination':target,'sourceEvidence':f'crawl-cache.json#pages{route}/directory_entries','currentMatch':bool(matches),'status':'MAPPED'if matches and target in release else'REVIEW','destinationStatus':rendered.get(target,{}).get('status'),'labelsSharingDestination':sum(x['destination']==target for x in originals)})
        for entry in rendered[route]['directory']:
            target=urlsplit(entry['href']).path
            if any(x['label']==entry['label']and x['destination']==target for x in originals):continue
            model=next((p for p in inventory if p['route']==target),{})
            directory.append({'directory':route,'category':'Current CMS reconciliation','label':entry['label'],'destination':target,'sourceEvidence':f'Wagtail {model.get("model")}#{model.get("id")}; source snapshot pages{target}','currentMatch':True,'status':'MAPPED'if target in release else'REVIEW','destinationStatus':rendered.get(target,{}).get('status'),'labelsSharingDestination':sum(urlsplit(x['href']).path==target for x in rendered[route]['directory'])})
    aliases=[]
    for route,prior in source.get('pages',{}).items():
        if route in rendered:continue
        response=localclient.get(route);target=response.get('Location',route)
        aliases.append({'route':route,'sourceStatus':prior.get('status'),'sourceFinal':prior.get('final'),'status':response.status_code,'destination':target,'coverage':'Canonical slash redirect'if response.status_code in (301,302,307,308) and urlsplit(target).path in release else'Existing utility search'if route=='/search/'and response.status_code==200 else'REVIEW'})
    for row in aliases:coverage.append({**row,'disposition':'SOURCE ALIAS / UTILITY','sourceEvidence':f'crawl-cache.json#pages{row["route"]}'})
    validation=[]
    for route,row in rendered.items():
        nodes={g['@id']:g for g in row['graph']if g.get('@id')};checks={'jsonParse':not row['jsonErrors'],'uniqueEntityIds':not row['duplicateEntityIds'],'canonical':row['canonical']==[PUBLIC+route],'breadcrumb':True,'authorIdentity':True,'humanAuthorType':True,'specialtyEnumeration':True}
        for g in row['graph']:
            kinds=g.get('@type',[]);kinds=[kinds]if isinstance(kinds,str)else kinds
            for key in ['medicalSpecialty','specialty']:
                if key in g:checks['specialtyEnumeration'] &= g[key]=='https://schema.org/Dermatology'
            if 'BreadcrumbList'in kinds:
                items=g['itemListElement'];checks['breadcrumb'] &= len(items)>=2 and [x['position']for x in items]==list(range(1,len(items)+1)) and all(x.get('name')and x.get('item','').startswith(PUBLIC+'/')for x in items)
            if 'BlogPosting'in kinds:
                author=nodes.get(g.get('author',{}).get('@id'),{});checks['authorIdentity'] &= bool(author.get('name')and author.get('url'))
                a=author.get('@type',[]);a=[a]if isinstance(a,str)else a
                checks['humanAuthorType'] &= 'Person'in a
        validation.append({'route':route,'checks':checks,'failed':[k for k,v in checks.items()if not v],'status':'PASS'if all(checks.values())else'FAIL'})
    answers=[]
    for row in inventory:
        if row['model']not in ['BlogPage','TreatmentPage','DoctorPage','ClinicPage']:continue
        page=next(p for p in pages if p.pk==row['id']);s=BeautifulSoup(localclient.get(row['route']).content,'html.parser')
        pairs=[]
        for h in s.select('article.st-prose h2,article.st-prose h3,article.st-prose summary'):
            paragraph=h.find_next('p');pairs.append({'heading':h.get_text(' ',strip=True),'anchor':h.get('id'),'sourceParagraph':paragraph.get_text(' ',strip=True)if paragraph else'','paragraphWords':len(paragraph.get_text(' ',strip=True).split())if paragraph else 0})
        answers.append({'route':row['route'],'sourceModel':row['model'],'introduction':getattr(page,'introduction',''),'author':row['author'],'reviewer':row['reviewer'],'medicalReviewDate':row['medicalReviewDate'],'cmsPublishedDate':row['publishedDate'],'headingsAndExistingPassages':pairs,'visibleAttribution':rendered[row['route']]['visibleByline'],'clinicalChanges':'NONE; evidence is existing published content, not new advice'})
    csvwrite(out/'aeo-coverage.csv',answers);(out/'aeo-coverage.json').write_text(json.dumps(answers,ensure_ascii=False,indent=2),encoding='utf-8')
    (out/'schema-validation.json').write_text(json.dumps({'scope':'Local graph structure, identities, required breadcrumb/author fields and specialty enumeration; not Google Rich Results Test or universal Schema.org validation','rows':validation},indent=2),encoding='utf-8')
    findings={'routes':len(rendered),'release':len(release),'held':len(held),'models':dict(Counter(r['model']for r in inventory)),'directories':dict(Counter(r['directory']for r in directory)),'brokenInternalLinks':broken,'brokenAnchors':anchors,'orphanedRelease':sorted(release-reach),'sitemapCount':len(sitemap_urls),'sitemapHeld':[u for u in sitemap_urls if '/areas/'in u],'sitemapMissingRelease':sorted(r for r in release if PUBLIC+r not in sitemap_urls),'duplicateTitles':{k:v for k,v in ((title,[r for r in release if rendered[r]['title']==title])for title in {rendered[r]['title']for r in release})if len(v)>1},'duplicateDescriptions':{k:v for k,v in ((desc,[r for r in release if rendered[r]['description']==desc])for desc in [list(d)for d in {tuple(rendered[r]['description'])for r in release}])if len(v)>1},'emptyMetadata':[r for r in release if not rendered[r]['title']or not any(rendered[r]['description'])],'robotsPublic':robots,'robotsRenderMisconfigurationProbe':stage_robots,'jsonErrors':{r:v['jsonErrors']for r,v in rendered.items()if v['jsonErrors']},'duplicateEntities':{r:v['duplicateEntityIds']for r,v in rendered.items()if v['duplicateEntityIds']},'duplicateHtmlIds':{r:v['duplicateHtmlIds']for r,v in rendered.items()if v['duplicateHtmlIds']}}
    result={'sourceSha':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'fixture':'Read-only local source-derived Wagtail; in-memory Site host simulation, no Site saves','phase':phase,'inventory':inventory,'rendered':rendered,'localComparisons':local,'extras':extras,'findings':findings,'sitemapUrls':sitemap_urls,'revisionsUnchanged':Revision.objects.count()==count}
    findings['sitemapMissingRelease']=[r for r in release if r not in {urlsplit(u).path for u in sitemap_urls}]
    findings['sitemapOriginNote']='Local Wagtail Site record intentionally uses http://localhost:8000; only path membership is a release gate in this fixture. Final Site hostname/PUBLIC_SITE_URL alignment requires pre-cutover verification.'
    findings['sitemapExcludedNoindex']=[r['route']for r in inventory if r['disposition']=='RELEASE'and r['noindex']]
    findings['directories']=dict(Counter(r['directory']for r in directory))
    findings['unmatchedDirectoryEntries']=[r for r in directory if r['status']!='MAPPED']
    findings['sourceAliases']=aliases
    findings['schemaFailures']=[r for r in validation if r['failed']]
    findings['privateMediaPublicationGates']=private_probes
    bodies=defaultdict(list)
    for route,row in rendered.items():
        if route in release and row['articleHash']:bodies[row['articleHash']].append(route)
    findings['duplicateClinicalArticleBodies']=[rows for rows in bodies.values()if len(rows)>1]
    assert len(release)==77 and len(held)==19
    assert findings['directories']=={'/conditions/':53,'/treatments/':52}
    assert len({(r['directory'],r['label'],r['destination'])for r in directory})==105
    assert result['revisionsUnchanged']
    (out/'audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');csvwrite(out/'coverage.csv',coverage);csvwrite(out/'directory-mapping.csv',directory)
    print(json.dumps(findings,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
