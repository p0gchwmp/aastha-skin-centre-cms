"""Focused contracts with an isolated, current production-style static manifest."""
import os,sys,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
os.environ.pop('DATABASE_URL',None)
os.environ['DJANGO_SETTINGS_MODULE']='aastha_cms.settings.quality'
import django
django.setup()
from django.conf import settings
from django.core.management import call_command
def main():
 settings.STATIC_ROOT=ROOT/'audit-artifacts/search-readiness-2026-11-17/test-staticfiles'
 print('Source SHA:',subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),flush=True)
 call_command('collectstatic',interactive=False,verbosity=0)
 call_command('test','home.test_seo_foundation','home.test_staging_robots','home.test_studio_v4_reading_room',
 'home.test_studio_v4.StudioV4ContractTests.test_v4_boundary_preserves_all_protected_renderers',
 'home.test_studio_v4.StudioV4ContractTests.test_v4_search_excludes_the_held_area_subtree',verbosity=1)

if __name__=='__main__':main()
