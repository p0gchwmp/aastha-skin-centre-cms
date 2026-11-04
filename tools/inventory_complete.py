"""Read-only inventory of the isolated public review fixture."""
import os,sys,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT));os.environ['DJANGO_SETTINGS_MODULE']='tools.complete_review_settings'
import django
django.setup()
from wagtail.models import Page
from home.models import ExactPageLayout
from home.complete_preview import family
rows=[]
for p in Page.objects.live().public().specific():
    if not p.url:continue
    layout=ExactPageLayout.objects.filter(path=p.url,enabled=True).first()
    rows.append({'type':type(p).__name__,'family':family(p),'title':p.title,'url':p.url,
                 'introduction':getattr(p,'introduction',''),'bodyBlocks':len(p.body) if hasattr(p,'body') else 0,
                 'exactLayout':bool(layout),'exactCharacters':len(layout.html) if layout else 0,
                 'heroImage':bool(getattr(p,'hero_image',None)),
                 'searchDescription':p.search_description,'seoTitle':p.seo_title})
out=ROOT/'audit-artifacts/complete-website-review';out.mkdir(exist_ok=True,parents=True)
(out/'route-inventory.json').write_text(json.dumps({'sourceSha':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'scope':'Isolated public seed; not a production database audit','pages':rows},ensure_ascii=False,indent=2),encoding='utf8')
from collections import Counter
print(len(rows),'published pages',dict(Counter(r['family'] for r in rows)))
print([(r['url'],r['exactCharacters']) for r in rows if r['family'] not in {'treatment','article'}])
