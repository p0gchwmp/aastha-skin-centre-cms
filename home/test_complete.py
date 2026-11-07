"""The complete local review is isolated and never rewrites CMS content."""
import os
from django.templatetags.static import static
from unittest.mock import patch
from django.test import RequestFactory,TestCase,override_settings
from home.complete_preview import enabled

@override_settings(COMPLETE_LOCAL_REVIEW=True,FLAGSHIP_LOCAL_REVIEW=True)
class CompleteBoundaryTests(TestCase):
    def test_only_explicit_loopback_setting_and_flag_enable_review(self):
        factory=RequestFactory()
        with patch.dict(os.environ,{'AASTHA_EDITORIAL_V37':'1'}):
            self.assertTrue(enabled(factory.get('/')))
            self.assertFalse(enabled(factory.get('/admin/')))
            self.assertFalse(enabled(factory.get('/?prototype=flagship-rich')))
            self.assertFalse(enabled(factory.get('/',HTTP_HOST='aastha-skin-centre-cms.onrender.com')))
        with patch.dict(os.environ,{'AASTHA_EDITORIAL_V37':'0'}):
            self.assertFalse(enabled(factory.get('/')))
        with override_settings(COMPLETE_LOCAL_REVIEW=False),patch.dict(os.environ,{'AASTHA_EDITORIAL_V37':'1'}):
            self.assertFalse(enabled(factory.get('/')))

    def test_home_has_shared_discoverable_navigation(self):
        with patch.dict(os.environ,{'AASTHA_EDITORIAL_V37':'1'}):
            response=self.client.get('/')
        self.assertEqual(response.status_code,200)
        self.assertContains(response,'ce-navigation')
        self.assertContains(response,'ce-footer')
        self.assertContains(response,static('css/complete-experience.css'))
        self.assertContains(response,'href="/privacy-policy/"')
        self.assertNotContains(response,static('css/release-v24.css'))

    def test_signature_comparison_is_preserved(self):
        with patch.dict(os.environ,{'AASTHA_EDITORIAL_V37':'1'}):
            response=self.client.get('/?prototype=flagship-rich')
        self.assertContains(response,'data-rich')
        self.assertNotContains(response,'ce-navigation')
        self.assertNotContains(response,static('css/complete-experience.css'))

    @override_settings(RICHNESS_LOCAL_REVIEW=True, COMPLETE_DEFAULT_VARIANT="richness")
    def test_richness_is_loopback_only_and_complete_comparison_still_renders(self):
        with patch.dict(os.environ, {"AASTHA_EDITORIAL_V37": "1"}):
            self.assertContains(self.client.get("/"), static('css/sitewide-richness.css'))
            baseline = self.client.get("/?prototype=complete")
            self.assertContains(baseline, static('css/complete-experience.css'))
            self.assertNotContains(baseline, static('css/sitewide-richness.css'))
            external = self.client.get(
                "/?prototype=richness", HTTP_HOST="aastha-skin-centre-cms.onrender.com", follow=True
            )
            self.assertNotContains(external, static('css/sitewide-richness.css'))

@override_settings(COMPLETE_LOCAL_REVIEW=True,COMPLETE_PAGE_FAMILIES=('treatment','doctor'))
class CompleteContentTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        from home.models import HomePage,ContentIndexPage,TreatmentPage,ExactPageLayout
        home=HomePage.objects.first()
        index=home.add_child(instance=ContentIndexPage(title='Review catalogue',slug='complete-catalogue'))
        cls.page=index.add_child(instance=TreatmentPage(title='Editable clinical guide',slug='editable-guide',introduction='Published introductory sentence.'))
        cls.page.save_revision().publish()
        cls.layout=ExactPageLayout.objects.create(path=cls.page.url,html='<main><h1>Original heading</h1><article class="prose"><section class="article-section"><h2>Assessment</h2><p>Clinical wording preserved verbatim.</p><details><summary>Existing question?</summary><p>Existing answer.</p></details></section></article></main>')

    def get_page(self):
        with patch.dict(os.environ,{'AASTHA_EDITORIAL_V37':'1'}):return self.client.get(self.page.url)

    def test_published_copy_and_exact_edits_render_without_revision_writes(self):
        from home.models import ExactPageLayout
        from wagtail.models import Revision
        before=Revision.objects.count();original=self.layout.html
        response=self.get_page()
        self.assertContains(response,'Clinical wording preserved verbatim.')
        self.assertContains(response,'Existing answer.')
        self.assertContains(response,'Editable clinical guide')
        self.assertContains(response,'ce-family-treatment')
        self.layout.refresh_from_db();self.assertEqual(self.layout.html,original)
        self.assertEqual(Revision.objects.count(),before)
        ExactPageLayout.objects.filter(pk=self.layout.pk).update(html=original.replace('Clinical wording preserved verbatim.','Updated by an editor.'))
        self.assertContains(self.get_page(),'Updated by an editor.')

    def test_builder_and_hybrid_additions_remain_editable(self):
        self.page.layout_additions=[('text',{'heading':'Editor addition','body':'<p>Hybrid content.</p>'})]
        self.page.save()
        self.assertContains(self.get_page(),'Hybrid content.')
        self.page.layout_mode='builder'
        self.page.body=[('hero',{'heading':'Builder heading','introduction':'Builder introduction.'}),('text',{'heading':'Builder section','body':'<p>Builder content.</p>'})]
        self.page.save()
        response=self.get_page()
        self.assertContains(response,'Builder content.')
        self.assertNotContains(response,'Clinical wording preserved verbatim.')

    def test_unsupported_seeded_schema_values_are_omitted(self):
        from home.complete_content import verified_review_schema
        value=verified_review_schema({'@graph':[{'@type':'Physician','name':'Dr. Cheena Langer','honorificSuffix':'Unverified','award':'Unverified'},{'@type':'MedicalClinic','openingHours':'Every day','priceRange':'500','url':'/locations/paloura/'}]})
        self.assertEqual(value['@graph'][0]['honorificSuffix'],'MD Dermatology, Venereology & Leprology')
        self.assertNotIn('award',value['@graph'][0]);self.assertNotIn('openingHours',value['@graph'][1])
        self.assertEqual(value['@graph'][1]['url'],'/locations/paloura/')

    def test_authorized_editor_userbar_remains_available(self):
        from django.contrib.auth import get_user_model
        editor=get_user_model().objects.create_superuser(username='local-complete-editor',email='editor@example.test',password='local-test-only')
        self.client.force_login(editor)
        self.assertContains(self.get_page(),'wagtail-userbar')

    def test_private_pages_are_excluded_from_public_search(self):
        from wagtail.models import PageViewRestriction
        from search.views import search
        from unittest.mock import patch as mock_patch
        # Observe the queryset passed into search; the public restriction must
        # filter the page before the backend sees it, independent of FTS indexing.
        PageViewRestriction.objects.create(page=self.page,restriction_type='password',password='local-test-only')
        from wagtail.query import PageQuerySet
        observed=[]
        def inspect_queryset(queryset,*args,**kwargs):
            observed.extend(queryset.values_list('pk',flat=True));return []
        with mock_patch.object(PageQuerySet,'search',inspect_queryset):
            response=search(RequestFactory().get('/search/?query=editable'))
        self.assertEqual(response.status_code,200)
        self.assertNotIn(self.page.pk,observed)

    def test_catalogue_excerpt_uses_clinical_copy_instead_of_legacy_credentials(self):
        from home.complete_content import directory_groups
        self.page.introduction='Dermatologist-led assessment and personalised care for a concern.'
        self.page.save()
        self.layout.html='<main><article class="prose"><section class="article-section"><p>Consult Dr. Cheena Langer, MBBS, MD Dermatology.</p></section><section class="article-section"><p>Existing clinical explanation of the concern.</p></section></article></main>'
        self.layout.save()
        groups=directory_groups(self.page.get_parent().specific,RequestFactory().get('/'))
        entry=next(p for group in groups for p in group['pages'] if p.pk==self.page.pk)
        self.assertEqual(entry.complete_excerpt,'Existing clinical explanation of the concern.')
        self.assertNotIn('MBBS',entry.complete_excerpt)
