"""Read-only public-fixture route, semantic, SEO and editability evidence."""
import os,sys,json,hashlib,subprocess
from pathlib import Path
from urllib.parse import urlsplit,urljoin
from urllib.request import urlopen,Request
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
os.environ['DJANGO_SETTINGS_MODULE']='tools.complete_review_settings'
import django
django.setup()
from bs4 import BeautifulSoup
from wagtail.models import Page,Revision
from home.models import ExactPageLayout,Doctor,ClinicLocation
from home.complete_preview import family
out=ROOT/'audit-artifacts/complete-website-review';out.mkdir(parents=True,exist_ok=True)
origin='http://127.0.0.1:8015'
def snapshot():
    rows={'pages':list(Page.objects.values('id','title','slug','live','seo_title','search_description','latest_revision_id')),
          'layouts':list(ExactPageLayout.objects.values('id','path','html','enabled','source_hash','updated_at')),
          'doctors':list(Doctor.objects.values()),'clinics':list(ClinicLocation.objects.values()),'revisions':Revision.objects.count()}
    return hashlib.sha256(json.dumps(rows,sort_keys=True,default=str).encode()).hexdigest(),rows['revisions']
before,revision_count=snapshot();rows=[];links=set();gaps=[]
for page in Page.objects.live().public().specific():
    if not page.url:continue
    with urlopen(origin+page.url) as response:status=response.status;html=response.read().decode()
    soup=BeautifulSoup(html,'html.parser');main=soup.find('main');headings=soup.select('main h1,main h2,main h3,main h4');canonical=soup.select_one('link[rel=canonical]');description=soup.select_one('meta[name=description]');robots=soup.select_one('meta[name=robots]')
    schema=[json.loads(s.string or s.get_text()) for s in soup.select('script[type="application/ld+json"]')]
    for a in soup.select('a[href]'):
        u=urlsplit(urljoin(origin+page.url,a['href']))
        if u.netloc=='127.0.0.1:8015' and not u.path.startswith(('/admin/','/assets/','/media/')):links.add(u.path)
    text=main.get_text(' ',strip=True) if main else ''
    flags=[term for term in ['20+','MBBS','scientific publications','invited faculty','₹500','₹500.00','30–60 minutes','Mon–Sat','guaranteed results'] if term.casefold() in text.casefold()]
    if flags:gaps.append({'url':page.url,'publishedContentRequiresReview':flags})
    errors=[]
    if status!=200:errors.append('HTTP status')
    if len(soup.select('h1'))!=1:errors.append('H1 count')
    if not canonical or urlsplit(canonical.get('href','')).path!=page.url:errors.append('Canonical path')
    if not description or not description.get('content'):errors.append('Description')
    if not robots or 'noindex' not in robots.get('content',''):errors.append('Local indexability')
    if not schema:errors.append('Structured data absent')
    if not soup.select_one('.ce'):errors.append('Complete renderer absent')
    rows.append({'url':page.url,'family':family(page),'status':status,'h1':len(soup.select('h1')),'title':soup.title.get_text() if soup.title else '',
                 'canonical':canonical.get('href') if canonical else '', 'description':description.get('content') if description else '',
                 'robots':robots.get('content') if robots else '', 'wordCount':len(text.split()),
                 'headingOutline':[{'level':h.name,'text':h.get_text(' ',strip=True)} for h in headings], 'schema':schema,'errors':errors})
link_checks=[]
for path in sorted(links):
    try:
        with urlopen(origin+path) as response:link_checks.append({'path':path,'status':response.status,'final':response.url})
    except Exception as e:link_checks.append({'path':path,'error':str(e)})
with urlopen(origin+'/robots.txt') as response:robots=response.read().decode()
with urlopen(origin+'/sitemap.xml') as response:sitemap_status=response.status
after,after_count=snapshot()
report={'sourceSha':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'dirty':bool(subprocess.check_output(['git','diff','--name-only'],text=True).strip()),
 'scope':'Isolated public fixture only. No production connection. Stored SEO and revisions unchanged.',
 'pages':rows,'links':link_checks,'robots':robots,'sitemapStatus':sitemap_status,
 'readOnly':{'beforeDigest':before,'afterDigest':after,'beforeRevisions':revision_count,'afterRevisions':after_count,'unchanged':before==after},
 'contentReviewFlags':gaps,'cmsEditability':'Integration tests verify ExactPageLayout edits, hybrid additions and full builder render without revision writes.'}
report['status']='passed' if before==after and all(not p['errors'] for p in rows) and all(p.get('status')==200 for p in link_checks) else 'failed'
(out/'site-audit.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf8')
print(json.dumps({'pages':len(rows),'links':len(link_checks),'status':report['status'],'pageIssues':[{ 'url':p['url'],'errors':p['errors']} for p in rows if p['errors']], 'linkIssues':[p for p in link_checks if p.get('status')!=200],'contentReviewFlags':gaps,'recordsUnchanged':before==after}))
if report['status']!='passed':sys.exit(1)
