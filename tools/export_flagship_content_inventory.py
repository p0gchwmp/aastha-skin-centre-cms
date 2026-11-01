"""Export only published public-fixture content used by the flagship review."""
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ['DJANGO_SETTINGS_MODULE'] = 'tools.v5_review_settings'
import django
django.setup()
from home.models import ClinicLocation, Doctor
from home.templatetags.editorial_flagship import flagship_content, flagship_title

out = ROOT / 'audit-artifacts/flagship-review'
out.mkdir(parents=True, exist_ok=True)
clinics = list(ClinicLocation.objects.filter(live=True, is_active=True, slug__in=['karan-nagar','paloura']))
content = flagship_content({'clinic_locations': clinics})
def page(p):
    return {'model': p.__class__.__name__, 'id': p.pk, 'title': p.title, 'displayLabel': flagship_title(p.title), 'url': p.url, 'published': bool(p.live), 'introduction': p.introduction}
doctor = Doctor.objects.filter(live=True,is_active=True,slug='dr-cheena-langer').first()
record = {
 'sourceSha':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
 'database':'Isolated public local seed; no production connection or revision rewriting.',
 'doctor': {'name':doctor.name,'cmsQualifications':doctor.qualifications,'shortBio':doctor.short_bio,'displayedQualification':'MD Dermatology, Venereology & Leprology','qualificationAuthority':'Owner-confirmed AGENTS.md; no CV awards, publications or experience counts asserted.'} if doctor else None,
 'concerns':[{'key':x['key'],'label':x['label'],'routes':[page(p) for p in x['pages']]} for x in content['concerns']],
 'exhibition':[{'title':x['title'],'routes':[page(p) for p in x['pages']]} for x in content['exhibitions']],
 'medical':[page(p) for p in content['medical']], 'procedural':[page(p) for p in content['procedural']],
 'journal':[{**page(p),'storedDateNotDisplayed':str(p.published_date),'dateNote':'Disposable seed publication date does not establish actual publication history.'} for p in content['journal']],
 'care':{'source':'Unchanged existing editorial_v37/homepage.html process-chapter copy','stages':content['care']},
 'clinics':[{'name':c.name,'slug':c.slug,'address':c.address,'maps':c.google_maps_url,'route':'/locations/'+c.slug+'/','displayedClinicHours':'10:00 AM to 8:00 PM','displayedDoctorHours':'11:00 AM to 3:00 PM' if c.slug=='karan-nagar' else '6:00 PM to 8:00 PM','authority':'Owner-confirmed slots in AGENTS.md, same-day availability confirmation. Outdated seed schedule is not rendered.'} for c in content['clinics']],
 'faq':{'sources':['Existing published HomePage advanced_html FAQ: appointment request and branch choice','Existing v37 care narrative','Owner-confirmed reception confirmation workflow'],'noUnverifiedAnswers':'No new prices, walk-in guarantees, efficacy, ratings or testimonials.'},
 'inventoryDocument':'AASTHA_FLAGSHIP_STORYBOARD.md',
}
(out/'content-source-inventory.json').write_text(json.dumps(record,indent=2,ensure_ascii=False),encoding='utf-8')
print(f"Published source inventory: {len(record['concerns'])} concern groups, {len(record['exhibition'])} exhibitions, {len(record['journal'])} articles, {len(record['clinics'])} clinics.")
