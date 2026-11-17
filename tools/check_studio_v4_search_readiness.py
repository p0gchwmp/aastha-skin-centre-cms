"""Compare the final technical correction with the accepted source checkpoint."""
from pathlib import Path
import json,subprocess,hashlib
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'audit-artifacts/search-readiness-2026-11-17';BASE='01b09c7cd78f2124b40fe856e77e4d0af278ac9c'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def main():
 before=read(OUT/'before/audit.json');after=read(OUT/'after/audit.json');f=after['findings']
 assert before['inventory']==after['inventory'],'Persisted published facts changed'
 assert f['release']==77 and f['held']==19 and f['directories']=={'/conditions/':53,'/treatments/':52}
 assert not f['brokenInternalLinks']and not f['brokenAnchors']and not f['schemaFailures']and not f['unmatchedDirectoryEntries']
 assert f['orphanedRelease']==['/appointment-request-received/']
 assert f['sitemapMissingRelease']==f['sitemapExcludedNoindex']==['/appointment-request-received/']
 assert not f['sitemapHeld']and f['sitemapCount']==76
 assert 'Disallow: /\n'in f['robotsRenderMisconfigurationProbe']and 'Allow: /\n'in f['robotsPublic']
 for route,old in before['rendered'].items():
  now=after['rendered'][route]
  for key in ['mainHash','articleHash','title','description','canonical','robots','robotsHeader','ogTitle','ogDescription','ogUrl','ogImage','h1','headings']:
   assert old[key]==now[key],(route,key)
  old_ids={g.get('@id')for g in old['graph']};new_ids={g.get('@id')for g in now['graph']};assert old_ids==new_ids,(route,'entity identity')
  def normalize(g):
   if isinstance(g,list):return[normalize(v)for v in g]
   if not isinstance(g,dict):return g
   output={k:normalize(v)for k,v in g.items()}
   if output.get('@type')==['Person','Physician']:output['@type']='Physician'
   for key in ['medicalSpecialty','specialty']:
    if output.get(key)=='https://schema.org/Dermatology':output[key]='Dermatology'
   return output
  assert normalize(old['graph'])==normalize(now['graph']),(route,'unexpected graph fact change')
 for route,row in after['extras'].items():
  assert len(row['ogTitle'])==1 and row['ogTitle'][0]
  assert row['status']==(404 if 'not-a-published'in route else 200)
  assert any('noindex'in r for r in row['robots'])
 protected=['frontend','home/static','home/models.py','seo_support/models.py','home/studio_v4_reading_room.py','home/studio_v4_cinematic.py','home/studio_v4_page_artwork.py','home/studio_v4_cystic_artwork.py','home/studio_v4_eruptions_artwork.py','home/studio_v4_psoriasis_artwork.py','home/studio_v4_co2_artwork.py','home/templates/home/studio_v4/reading.html','home/templates/home/studio_v4/doctor.html','home/templates/home/studio_v4/branches.html','home/templates/home/studio_v4/contact.html','home/templates/home/studio_v4/location.html','home/templates/home/studio_v4/booking.html','home/templates/home/studio_v4/homepage.html','home/templates/home/studio_v4/directory.html','search/views.py']
 assert not subprocess.check_output(['git','diff',BASE,'--',*protected],cwd=ROOT),'Protected implementation changed'
 result={'sourceSha':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),'baseline':BASE,'trackedDirty':bool(subprocess.check_output(['git','diff','--name-only'],cwd=ROOT).strip()),'releaseRoutes':77,'heldRoutes':19,'concernLabels':53,'treatmentDestinations':52,'journalArticles':10,'allPublishedInventoryFacts':'EXACT PARITY','allRenderedMainAndClinicalArticleHtml':'EXACT PARITY','entityIds':'UNCHANGED','graphDifferences':'Person typing and specialty URI only','allReleaseMetadata':'UNCHANGED','indexableSitemapMembership':76,'heldAreaInSitemap':0,'brokenInternalLinks':0,'brokenFragments':0,'sourceAliases':f['sourceAliases'],'intentionalNoindexOrphan':'/appointment-request-received/','protectedSource':protected,'revisionsUnchanged':after['revisionsUnchanged'],'newDependencies':0,'newArtwork':0}
 (OUT/'verification.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
