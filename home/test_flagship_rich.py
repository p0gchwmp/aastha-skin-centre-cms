"""Local enrichment must preserve the approved foundation and public boundary."""
import os
from django.templatetags.static import static
from unittest.mock import patch
from django.test import TestCase, override_settings

@override_settings(DEBUG=False,FLAGSHIP_LOCAL_REVIEW=True)
class EnrichmentIsolationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        from wagtail.models import Page
        from home.models import ContentIndexPage, TreatmentPage
        parent=Page.get_first_root_node().add_child(instance=ContentIndexPage(title='Public review treatments',slug='review-treatments'))
        for slug in ['acne-treatment','pigmentation-treatment','hair-fall-treatment','laser-hair-reduction','eczema-atopic-dermatitis-treatment']:
            page=parent.add_child(instance=TreatmentPage(title=slug.replace('-',' ').title(),slug=slug))
            page.save_revision().publish()

    def request(self, variant='flagship-rich', host='testserver'):
        with patch.dict(os.environ,{'AASTHA_EDITORIAL_V37':'1'}):
            return self.client.get('/?prototype='+variant,HTTP_HOST=host)

    def test_complete_folio_only_in_local_enrichment(self):
        rich=self.request()
        self.assertEqual(rich.status_code,200)
        self.assertContains(rich,'data-folio-sheet',count=5)
        self.assertContains(rich,static('css/editorial-flagship-rich.css'))
        self.assertContains(rich,static('ui/flagship-rich.js'))
        stable=self.request('flagship')
        self.assertNotContains(stable,'data-folio-sheet')
        self.assertNotContains(stable,static('css/editorial-flagship-rich.css'))

    def test_hosted_query_cannot_activate_enrichment(self):
        self.assertNotContains(self.request(host='aastha-skin-centre-cms.onrender.com'),'data-rich')

    @override_settings(FLAGSHIP_LOCAL_REVIEW=False)
    def test_disabled_review_cannot_activate_enrichment(self):
        self.assertNotContains(self.request(),'data-rich')

    def test_legacy_mode_cannot_activate_enrichment(self):
        with patch.dict(os.environ,{'AASTHA_EDITORIAL_V37':'0'}):
            self.assertNotContains(self.client.get('/?prototype=flagship-rich'),'data-rich')
