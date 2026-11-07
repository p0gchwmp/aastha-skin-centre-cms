"""Protected renderer, published content and real request contracts."""
import os
from django.templatetags.static import static
from unittest.mock import patch
from django.test import TestCase,RequestFactory,override_settings
from home.complete_preview import studio_enabled

@override_settings(STUDIO_LOCAL_REVIEW=True,COMPLETE_LOCAL_REVIEW=True,
                   COMPLETE_DEFAULT_VARIANT='studio',CARE_DEFAULT_HOME=False,
                   FLAGSHIP_LOCAL_REVIEW=True,
                   COMPLETE_PAGE_FAMILIES=('doctor','treatment','directory','journal','article','location','locations','booking','contact','about','utility'))
class StudioContractTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        from django.core.management import call_command
        from io import StringIO
        call_command('initialize_cms',stdout=StringIO())

    def get(self,path):
        with patch.dict(os.environ,{'AASTHA_EDITORIAL_V37':'1'}):
            return self.client.get(path)

    def test_local_opt_in_does_not_promote_public_or_rollback(self):
        factory=RequestFactory()
        with patch.dict(os.environ,{'AASTHA_EDITORIAL_V37':'1'}):
            self.assertTrue(studio_enabled(factory.get('/')))
            for path,host in [('/admin/','testserver'),('/','www.aasthaskincentre.in'),('/','staging.onrender.com'),('/?prototype=care','testserver')]:
                self.assertFalse(studio_enabled(factory.get(path,HTTP_HOST=host)))
        with patch.dict(os.environ,{'AASTHA_EDITORIAL_V37':'0'}):
            self.assertFalse(studio_enabled(factory.get('/')))
        with override_settings(STUDIO_LOCAL_REVIEW=False):
            self.assertFalse(studio_enabled(factory.get('/')))

    def test_homepage_is_real_cms_content_with_published_treatments(self):
        response=self.get('/')
        self.assertEqual(response.status_code,200)
        self.assertContains(response,'data-studio')
        self.assertContains(response,'Skin in')
        self.assertContains(response,'/treatments/acne-treatment/')
        self.assertContains(response,'/book-appointment/')
        self.assertNotContains(response,'ui/studio-gsap')
        self.assertNotContains(response,static('ui/flagship.js'))

    def test_reading_is_live_editable_without_revision_side_effect(self):
        from home.models import TreatmentPage,ExactPageLayout
        from wagtail.models import Revision
        page=TreatmentPage.objects.first()
        layout=ExactPageLayout.objects.filter(path=page.url).first()
        before=Revision.objects.count()
        original=layout.html
        layout.html='<main><article class="prose"><section><h2>Existing clinical heading</h2><p>Exact editor-approved wording.</p></section></article></main>'
        layout.save()
        response=self.get(page.url)
        self.assertContains(response,'Exact editor-approved wording.')
        self.assertContains(response,'Existing clinical heading')
        self.assertContains(response,'data-st-reading')
        layout.refresh_from_db()
        self.assertIn('Exact editor-approved wording.',layout.html)
        self.assertEqual(Revision.objects.count(),before)
        layout.html=original;layout.save()

    def test_request_keeps_existing_controller_and_honest_semantics(self):
        response=self.get('/book-appointment/')
        self.assertContains(response,'data-appointment-form')
        self.assertContains(response,'appointment-form-controller')
        self.assertContains(response,'Reception confirms')
        self.assertContains(response,'Review &amp; send')
        self.assertContains(response,'name="consent" required')

    def test_medical_families_use_the_new_template_without_changing_routes(self):
        for path in ['/dr-cheena-langer/','/treatments/','/conditions/','/treatments/acne-scar-treatment/','/blog/','/locations/karan-nagar/','/contact/','/about/']:
            with self.subTest(path=path):
                response=self.get(path)
                self.assertEqual(response.status_code,200)
                self.assertContains(response,'data-studio')

    def test_editor_is_authenticated_and_keeps_native_page_fields(self):
        from django.contrib.auth import get_user_model
        from home.models import HomePage
        editor=get_user_model().objects.create_superuser(username='studio-editor-test',email='editor@example.invalid',password='isolated-test-only')
        self.client.force_login(editor)
        response=self.client.get(f'/admin/pages/{HomePage.objects.first().pk}/edit/')
        self.assertEqual(response.status_code,200)
        self.assertNotContains(response,'data-studio')
