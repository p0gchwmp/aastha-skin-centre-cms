"""Local V4 scene boundaries and editable source truth."""
import os
from types import SimpleNamespace
from unittest.mock import patch
from django.test import RequestFactory, override_settings
from home import test_studio_v3 as v3_tests
from home.complete_preview import studio_v4_enabled
from home.templatetags.editorial_studio_v4 import v4_topic, v4_considerations


@override_settings(STUDIO_V4_LOCAL_REVIEW=True, STUDIO_V3_LOCAL_REVIEW=True,
                   ROOT_URLCONF='tools.studio_v3_urls')
class StudioV4ContractTests(v3_tests.StudioV3ContractTests):
    directory_preview_marker = 'data-v4-directory-preview'
    journal_marker = 'data-v4-journal-index'

    @override_settings(STUDIO_V4_RELEASE=True, ROOT_URLCONF="aastha_cms.urls")
    def test_directory_retains_concern_labels_sharing_one_guide(self):
        from bs4 import BeautifulSoup

        response = self.client.get("/conditions/")
        self.assertEqual(response.status_code, 200)
        directory = BeautifulSoup(response.content, "html.parser").select_one("[data-v4-directory]")
        acne = directory.select_one("#acne-pimples-and-scars")
        links = {link.get_text(strip=True): link["href"] for link in acne.select("h3 a")}
        for label in ("Teenage acne", "Adult acne", "Hormonal acne", "Blackheads and active acne"):
            self.assertEqual(links[label], "/treatments/acne-treatment/")
        children = directory.select_one("#childrens-dermatology")
        self.assertIsNotNone(children.select_one('a[href="/treatments/scabies-treatment/"]'))
        self.assertEqual(self.client.get("/conditions/teenage-acne/").status_code, 404)

    @override_settings(STUDIO_V4_RELEASE=True, ROOT_URLCONF="aastha_cms.urls")
    def test_published_condition_and_procedure_have_distinct_reading_entries(self):
        condition = self.client.get("/treatments/acne-treatment/")
        self.assertContains(condition, 'data-v4-scene="C01"')
        self.assertContains(condition, "Explore the concern")
        from bs4 import BeautifulSoup

        doc = BeautifulSoup(condition.content, "html.parser")
        jump_links = doc.select(".v4-opening-index a")
        self.assertGreater(len(jump_links), 0)
        for link in jump_links:
            self.assertIsNotNone(doc.find(id=link["href"][1:]))
        procedure = self.client.get("/treatments/fractional-co2-laser/")
        self.assertContains(procedure, 'data-v4-scene="T01"')
        self.assertContains(procedure, 'Before your visit')
        self.assertContains(procedure, 'data-v7-folio')
        self.assertNotContains(procedure, 'data-v4-visit-leaf')
        self.assertContains(procedure, 'id="visit-reading-points"')
        booking = self.client.get("/book-appointment/")
        self.assertContains(booking, "Common appointment questions")
        self.assertContains(booking, "Review and send your prepared message in WhatsApp.")

    @override_settings(STUDIO_V4_RELEASE=True, ROOT_URLCONF="aastha_cms.urls")
    def test_profile_and_branch_faqs_reuse_current_clinic_fields(self):
        from home.models import ClinicLocation

        ClinicLocation.objects.filter(slug="karan-nagar").update(
            doctor_hours="Verified review window", reception_hours="Verified reception window",
        )
        for path in ("/", "/locations/", "/locations/karan-nagar/"):
            self.assertContains(self.client.get(path), "Verified reception window")
        physician = self.client.get("/dr-cheena-langer/")
        self.assertContains(physician, "Frequently asked questions")
        self.assertContains(physician, "dermacon2024hyderabad.com")
        for slug in ("karan-nagar", "paloura"):
            branch = self.client.get(f"/locations/{slug}/")
            self.assertContains(branch, "Frequently asked questions")
            self.assertContains(branch, "Confirm same-day availability with reception")
            self.assertContains(branch, "to confirm Sunday clinic hours")
        self.assertContains(self.client.get("/locations/karan-nagar/"), "Verified review window", count=2)

    @override_settings(STUDIO_V4_RELEASE=True, ROOT_URLCONF="aastha_cms.urls")
    def test_peels_retains_the_guide_and_excludes_unverified_academic_copy(self):
        response = self.client.get("/treatments/chemical-peels/")
        self.assertContains(response, "Frequently asked questions")
        self.assertContains(response, "Discuss a peel in consultation")
        self.assertNotContains(response, "Documented academic engagement")
        self.assertNotContains(response, "invited faculty")

    @override_settings(STUDIO_V4_RELEASE=True, ROOT_URLCONF="aastha_cms.urls")
    def test_v4_search_excludes_the_held_area_subtree(self):
        area = self.client.get("/areas/bakshi-nagar/")
        self.assertEqual(area.status_code, 200)
        result = self.client.get("/search/", {"query": "Bakshi Nagar"})
        self.assertNotContains(result, "/areas/bakshi-nagar/")
        self.assertContains(result, "/locations/karan-nagar/")

    def test_v4_boundary_preserves_all_protected_renderers(self):
        factory = RequestFactory()
        with patch.dict(os.environ, {'AASTHA_EDITORIAL_V37': '1'}):
            self.assertTrue(studio_v4_enabled(factory.get('/')))
            for path, host in [('/?prototype=studio-v3', 'testserver'),
                               ('/?prototype=studio-v2', 'testserver'),
                               ('/', 'www.aasthaskincentre.in'),
                               ('/admin/', 'testserver')]:
                self.assertFalse(studio_v4_enabled(factory.get(path, HTTP_HOST=host)))
            self.assertContains(self.client.get('/'), 'data-v4 ')
            self.assertNotContains(self.client.get('/?prototype=studio-v3'), 'data-v4 ')
            self.assertContains(self.client.get('/?prototype=studio-v3'), 'data-v3 ')
            self.assertNotContains(self.client.get('/?prototype=studio-v2'), 'data-v3 ')
        with override_settings(STUDIO_V4_LOCAL_REVIEW=False):
            self.assertFalse(studio_v4_enabled(factory.get('/')))
        with patch.dict(os.environ, {'AASTHA_EDITORIAL_V37': '0'}):
            self.assertFalse(studio_v4_enabled(factory.get('/')))

    @override_settings(
        ROOT_URLCONF="aastha_cms.urls",
        COMPLETE_LOCAL_REVIEW=False,
        ALLOWED_HOSTS=["www.aasthaskincentre.in", "testserver"],
        PUBLIC_SITE_HOST="www.aasthaskincentre.in",
        PUBLIC_SITE_URL="https://www.aasthaskincentre.in",
        STUDIO_V4_ARTWORK_REVIEW=True,
        STUDIO_V4_CREATIVE_REVIEW=True,
        STUDIO_V4_DERMA_DEW=False,
        EDITORIAL_PROTOTYPE_QUERIES=False,
    )
    def test_release_selector_is_independent_of_host_query_and_legacy_flag(self):
        from bs4 import BeautifulSoup

        hostile_query = "?prototype=studio&artwork-study=1&cover=question&specimen=1&avatar=bloom&scroll=compare"
        public_host = {"HTTP_HOST": "www.aasthaskincentre.in"}
        routes = ("/", "/blog/", "/blog/post-acne-dark-marks/", "/treatments/acne-scar-treatment/",
                  "/book-appointment/", "/search/")
        with override_settings(STUDIO_V4_RELEASE=False):
            for route in routes:
                for host in ("testserver", "www.aasthaskincentre.in"):
                    self.assertNotContains(self.client.get(route + hostile_query, HTTP_HOST=host), "data-v4 ")

        with override_settings(STUDIO_V4_RELEASE=False), patch.dict(os.environ, {"AASTHA_EDITORIAL_V37": "1"}):
            ordinary = self.client.get("/", **public_host).content
            for variant in ("v5-1", "v4", "direction1"):
                self.assertEqual(self.client.get(f"/?prototype={variant}", **public_host).content, ordinary)

        with override_settings(STUDIO_V4_RELEASE=True), patch.dict(os.environ, {"AASTHA_EDITORIAL_V37": "0"}):
            for route in routes:
                response = self.client.get(route + hostile_query, **public_host)
                self.assertContains(response, "data-v4 ")
                for marker in ("/__artwork-review/", "data-artwork-placement", "Preserved local editions",
                               "studio-v4-avatar/", "data-v4-scroll-proof", "v4-paper-folio"):
                    self.assertNotContains(response, marker)
                self.assertEqual(response.content, self.client.get(route, **public_host).content)
                if route in ("/blog/", "/blog/post-acne-dark-marks/"):
                    doc = BeautifulSoup(response.content, "html.parser")
                    plate = doc.select_one(".v4-pih-plate")
                    self.assertIsNotNone(plate)
                    self.assertIsNone(plate.select_one("img, picture"))
            home = self.client.get("/", **public_host)
            self.assertEqual(BeautifulSoup(home.content, "html.parser").select_one("[data-v4]")["data-cover"], "publication")
            self.assertContains(home, "data-v4-guide")
            self.assertContains(home, "data-guide-choice")
            self.assertContains(home, "studio-v4-atlas-bundle.css")
            self.assertContains(home, "bricolage-grotesque-latin-variable.woff2")
            self.assertNotContains(home, "data-release-atlas-photo")
            self.assertNotContains(home, "cotton-detail")
            self.assertContains(home, "width-280.format-webp")
            journal = self.client.get("/blog/", **public_host)
            self.assertContains(journal, "-screen-journal-mobile-672.webp")
            gallery = self.client.get("/treatments/acne-scar-treatment/", **public_host)
            self.assertNotContains(gallery, "clinical-results/")
            self.assertNotContains(gallery, 'data-v4-scene="T03"')

            home_document = BeautifulSoup(home.content, "html.parser")
            for key, labels in {
                "laser": ("Laser Hair Reduction", "Laser Tattoo Removal"),
                "aesthetic": ("Botulinum Toxin", "Chemical Peel", "MNRF"),
            }.items():
                plate = home_document.select_one(f"#atlas-{key} .v5-subject-plate")
                self.assertIsNotNone(plate)
                self.assertIsNone(plate.select_one("img, picture"))
                linked_titles = [
                    link.get_text(strip=True)
                    for link in home_document.select(f"#atlas-{key} .v4-atlas-reading nav a")
                ]
                self.assertGreaterEqual(len(linked_titles), 2)
                for label in labels:
                    self.assertTrue(any(label.casefold() in title.casefold() for title in linked_titles))

            for route in ("/creative-lab/", "/__artwork-review/p01-540.webp", "/media/p02-540.webp"):
                self.assertEqual(self.client.get(route, **public_host).status_code, 404)

            with override_settings(STUDIO_V4_DERMA_DEW=True):
                booking = self.client.get("/book-appointment/" + hostile_query, **public_host)
                self.assertContains(booking, "studio-v4-avatar/dew.webp")
                self.assertNotContains(booking, "studio-v4-avatar/bloom.webp")

        with override_settings(STUDIO_V4_RELEASE=False):
            self.assertNotContains(self.client.get("/" + hostile_query, **public_host), "data-v4 ")

    @override_settings(STUDIO_V4_RELEASE=True, ROOT_URLCONF="aastha_cms.urls")
    def test_clinical_folio_moves_one_source_checklist_without_changing_clinical_content(self):
        from bs4 import BeautifulSoup

        path = '/treatments/fractional-co2-laser/'
        with override_settings(STUDIO_V4_CINEMATIC_REVIEW=False, STUDIO_V4_FOLIO_REVIEW=False):
            before = BeautifulSoup(self.client.get(path).content, 'html.parser')
        with override_settings(STUDIO_V4_CINEMATIC_REVIEW=True, STUDIO_V4_FOLIO_REVIEW=True):
            after = BeautifulSoup(self.client.get(path).content, 'html.parser')
        self.assertEqual(before.select_one('article.st-prose').decode_contents(), after.select_one('article.st-prose').decode_contents())
        self.assertEqual([s.get_text() for s in before.select('script[type="application/ld+json"]')], [s.get_text() for s in after.select('script[type="application/ld+json"]')])
        self.assertEqual(before.select_one('link[rel="canonical"]')['href'], after.select_one('link[rel="canonical"]')['href'])
        self.assertEqual(len(after.select('[data-v3-reading-points]')), 1)
        self.assertEqual(len(after.select('[data-v4-visit-leaf]')), 0)
        self.assertIsNotNone(after.select_one('.v7-reading-column [data-v7-folio]'))
        for link in after.select('.v7-reading-point a'):
            self.assertIsNotNone(after.select_one('article.st-prose').find(id=link['href'][1:]))

    @override_settings(STUDIO_V4_RELEASE=True, ROOT_URLCONF="aastha_cms.urls")
    def test_v4_does_not_build_an_inapplicable_legacy_clinical_hero(self):
        from unittest.mock import patch

        # A portable private review deliberately excludes patient-result binaries.
        # Rendering V4 must not resolve a legacy gallery that has no destination slot.
        with patch('home.exact_editor_setup.hero_gallery_markup', side_effect=RuntimeError('Held clinical media is absent')) as legacy_hero:
            self.assertContains(self.client.get('/treatments/laser-hair-reduction/'), 'data-v4 ')
        legacy_hero.assert_not_called()

    @override_settings(STUDIO_V4_RELEASE=True, ROOT_URLCONF="aastha_cms.urls")
    def test_release_folio_requires_procedure_context_but_no_private_flag(self):
        with override_settings(STUDIO_V4_CINEMATIC_REVIEW=True, STUDIO_V4_FOLIO_REVIEW=True,
                               ALLOWED_HOSTS=['testserver', 'www.aasthaskincentre.in']):
            self.assertContains(self.client.get('/treatments/fractional-co2-laser/'), 'data-v7-folio')
            for path in ['/', '/book-appointment/', '/blog/', '/treatments/eczema-atopic-dermatitis-treatment/']:
                self.assertNotContains(self.client.get(path), 'data-v7-folio')
                self.assertNotContains(self.client.get(path), 'studio-v4-clinical-folio-bundle')
            self.assertContains(self.client.get('/treatments/fractional-co2-laser/', HTTP_HOST='www.aasthaskincentre.in'), 'data-v7-folio')
            with override_settings(STUDIO_V4_FOLIO_REVIEW=False):
                self.assertContains(self.client.get('/treatments/fractional-co2-laser/'), 'data-v7-folio')

    @override_settings(STUDIO_V4_RELEASE=True, STUDIO_V4_CINEMATIC_REVIEW=True,
                       STUDIO_V4_FOLIO_REVIEW=True, ROOT_URLCONF="aastha_cms.urls")
    def test_folio_checklist_has_no_collapsible_modal_state_and_uses_published_policy(self):
        from bs4 import BeautifulSoup
        from home.models import SiteSettings
        from wagtail.models import Site

        policy = SiteSettings.for_site(Site.objects.get(is_default_site=True))
        policy.consultation_fee = '678.50'
        policy.follow_up_days = 17
        policy.save(update_fields=['consultation_fee', 'follow_up_days'])
        soup = BeautifulSoup(self.client.get('/treatments/fractional-co2-laser/').content, 'html.parser')
        folio = soup.select_one('[data-v7-folio]')
        self.assertFalse(folio.select('details, summary'))
        self.assertEqual(len(folio.select('[data-v3-reading-points]')), 1)
        self.assertEqual(len(folio.select('[data-folio-points-content]')), 1)
        self.assertEqual(len(folio.select('input[type="checkbox"]')), 6)
        self.assertIn('678.50', folio.select_one('.v7-paper-policy').get_text())
        self.assertIn('within 17 days', folio.select_one('.v7-paper-policy').get_text())
        self.assertFalse(folio.select('.v7-folio-intro, .v7-folio-source'))
        self.assertFalse(soup.select('.v5-chapter-strip'))
        self.assertIsNotNone(soup.select_one('#reading-contents'))
        self.assertFalse(soup.select_one('#reading-contents details[open]'))
        self.assertEqual(len(soup.select('h1')), 1)
        self.assertIsNotNone(folio.select_one('[data-folio-jacket] > [data-folio-drag]'))

    @override_settings(STUDIO_V4_RELEASE=True, STUDIO_V4_CINEMATIC_REVIEW=True,
                       STUDIO_V4_ATLAS_REVIEW=True, ROOT_URLCONF="aastha_cms.urls")
    def test_atlas_featured_shortcut_preserves_the_complete_canonical_guide_list(self):
        from bs4 import BeautifulSoup

        soup = BeautifulSoup(self.client.get('/').content, 'html.parser')
        for panel in soup.select('[data-atlas-panel]'):
            featured = panel.select_one('[data-atlas-featured]')
            guides = panel.select('.v4-atlas-reading nav [data-atlas-guide]')
            self.assertIn(featured['href'], [a['href'] for a in guides])
            self.assertGreaterEqual(len(guides), 2)
            self.assertNotEqual(featured['aria-label'], guides[0].get('aria-label', guides[0].get_text()))
        ids = [node['id'] for node in soup.select('[id]')]
        self.assertEqual(len(ids), len(set(ids)))

    @override_settings(STUDIO_V4_RELEASE=True, ROOT_URLCONF="aastha_cms.urls")
    def test_atlas_has_one_homepage_boundary_in_release(self):
        from bs4 import BeautifulSoup

        with override_settings(STUDIO_V4_CINEMATIC_REVIEW=True, STUDIO_V4_ATLAS_REVIEW=True,
                               ALLOWED_HOSTS=['testserver', 'www.aasthaskincentre.in']):
            local = self.client.get('/')
            self.assertContains(local, 'data-v6-atlas')
            document = BeautifulSoup(local.content, 'html.parser')
            atlas = document.select_one('[data-v6-atlas]')
            self.assertEqual(len(atlas.select('[data-atlas-choice]')), 6)
            self.assertEqual(len(atlas.select('[data-atlas-panel]')), 6)
            for link in atlas.select('.v4-atlas-reading nav a'):
                self.assertEqual(self.client.get(link['href']).status_code, 200)
            self.assertNotContains(self.client.get('/book-appointment/'), 'studio-v4-atlas-bundle')
            public = self.client.get('/', HTTP_HOST='www.aasthaskincentre.in')
            self.assertContains(public, 'data-v6-atlas')
            self.assertContains(public, 'studio-v4-atlas-bundle')
            self.assertContains(public, 'data-cinematic-collection')
            self.assertNotContains(public, '/__cinematic-review/')
            public_atlas = BeautifulSoup(public.content, "html.parser").select_one('[data-v6-atlas]')
            self.assertEqual(len(public_atlas.select('.v5-subject-plate')), 6)
            with override_settings(STUDIO_V4_ATLAS_REVIEW=False, STUDIO_V4_CINEMATIC_REVIEW=False):
                self.assertContains(self.client.get('/'), 'data-v6-atlas')

    @override_settings(STUDIO_V4_RELEASE=True, ROOT_URLCONF="aastha_cms.urls")
    def test_cinematic_candidates_require_flag_and_local_host(self):
        from tempfile import TemporaryDirectory
        from pathlib import Path

        path = "/__cinematic-review/hair-640.webp"
        with TemporaryDirectory() as directory:
            Path(directory, "hair-640.webp").write_bytes(b"local-review-fixture")
            with override_settings(
                STUDIO_V4_CINEMATIC_REVIEW=True,
                STUDIO_V4_CINEMATIC_ASSET_ROOT=directory,
                ALLOWED_HOSTS=["testserver", "www.aasthaskincentre.in"],
            ):
                self.assertContains(self.client.get("/"), "data-cinematic-collection")
                cover = self.client.get("/treatments/laser-hair-reduction/")
                self.assertEqual(cover.status_code, 200)
                self.assertNotContains(self.client.get("/blog/post-acne-dark-marks/"), '/__cinematic-review/')
                private = self.client.get(path)
                self.assertEqual(private.status_code, 200)
                self.assertEqual(private["Content-Type"], "image/webp")
                self.assertIn("private", private["Cache-Control"])
                private.close()
                public = {"HTTP_HOST": "www.aasthaskincentre.in"}
                self.assertNotContains(self.client.get("/", **public), "/__cinematic-review/")
                self.assertNotContains(self.client.get("/treatments/laser-hair-reduction/", **public), "/__cinematic-review/")
                self.assertEqual(self.client.get(path, **public).status_code, 404)
                self.assertEqual(self.client.get("/__cinematic-review/unknown-640.webp").status_code, 404)
                self.assertEqual(self.client.get("/__cinematic-review/hair-999.webp").status_code, 404)
            with override_settings(STUDIO_V4_CINEMATIC_REVIEW=False):
                self.assertContains(self.client.get("/?cinematic=1"), "data-v5-cinematic")
                self.assertNotContains(self.client.get("/?cinematic=1"), "/__cinematic-review/")
                self.assertEqual(self.client.get(path + "?cinematic=1").status_code, 404)

    def test_result_assets_require_private_review(self):
        from django.http import HttpResponse
        from home.middleware import StudioV4ClinicalAssetHoldMiddleware

        factory = RequestFactory()
        route = "/treatments/acne-scar-treatment/"
        asset = factory.get("/assets/images/clinical-results/example/example-01.webp")
        asset_middleware = StudioV4ClinicalAssetHoldMiddleware(lambda request: HttpResponse())

        with patch.dict(os.environ, {"AASTHA_EDITORIAL_V37": "1"}):
            with override_settings(STUDIO_V4_RELEASE=False, STUDIO_V4_CLINICAL_RESULTS_REVIEW=False):
                self.assertNotContains(self.get(route + "?clinical-results-review=1"), "clinical-results/")
                self.assertEqual(asset_middleware(asset).status_code, 200)
            with override_settings(STUDIO_V4_RELEASE=False, STUDIO_V4_CLINICAL_RESULTS_REVIEW=True):
                self.assertNotContains(self.get(route), "clinical-results/")
                self.assertContains(self.get(route + "?clinical-results-review=1"), "clinical-results/")
            with override_settings(STUDIO_V4_RELEASE=True, STUDIO_V4_CLINICAL_RESULTS_REVIEW=True):
                self.assertNotContains(self.get(route + "?clinical-results-review=1"), "clinical-results/")
                held = asset_middleware(asset)
                self.assertEqual(held.status_code, 404)
                self.assertEqual(held["Cache-Control"], "no-store")

    def test_artwork_requires_local_v4_and_explicit_review_query(self):
        from home.templatetags.studio_v4_artwork import active, v4_artwork

        factory = RequestFactory()
        review = factory.get("/?artwork-study=1")
        with patch.dict(os.environ, {"AASTHA_EDITORIAL_V37": "1"}):
            with override_settings(STUDIO_V4_ARTWORK_REVIEW=False):
                self.assertFalse(active(review))
            with override_settings(STUDIO_V4_ARTWORK_REVIEW=True):
                self.assertTrue(active(review))
                self.assertFalse(active(factory.get("/")))
                self.assertFalse(active(factory.get("/?artwork-study=1&prototype=studio-v3")))
                for path in ("/", "/blog/", "/blog/post-acne-dark-marks/", "/treatments/acne-scar-treatment/"):
                    self.assertFalse(active(factory.get(path + "?artwork-study=1", HTTP_HOST="www.aasthaskincentre.in")))
                self.assertFalse(active(factory.get("/book-appointment/?artwork-study=1")))
                self.assertIsNone(v4_artwork({"request": review}, "acne-scar-treatment"))
                response = self.client.get("/?artwork-study=1")
                self.assertContains(response, 'data-artwork-placement="p01"')
                from bs4 import BeautifulSoup
                atlas = BeautifulSoup(response.content, "html.parser")
                self.assertEqual(atlas.select_one("[data-atlas-panel]")["data-atlas-panel"], "hair")
                self.assertNotContains(self.client.get("/"), "/__artwork-review/")
                for path in ("/blog/", "/blog/post-acne-dark-marks/"):
                    editorial = self.client.get(path + "?artwork-study=1")
                    self.assertContains(editorial, 'class="v4-pih-plate"')
                    self.assertNotContains(editorial, "/__artwork-review/p02")
                route = "/treatments/acne-scar-treatment/"
                self.assertNotContains(self.client.get(route), "p03-640.avif")
                treatment = self.client.get(route + "?artwork-study=1")
                self.assertEqual(treatment.status_code, 200)
                self.assertContains(treatment, "v4-reading-cover")


    def test_source_backed_discovery_and_native_fallback(self):
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(self.get('/').content, 'html.parser')
        self.assertEqual(len(soup.select('[data-folio-sheet]')), 6)
        self.assertEqual(len(soup.select('[data-atlas-choice]')), 6)
        self.assertEqual(len(soup.select('.v4-scope-index details')), 4)
        self.assertGreater(len(soup.select('[data-v4-scope-link]')), 0)
        self.assertTrue(all(a['href'].startswith('/treatments/') for a in soup.select('[data-v4-scope-link]')))
        self.assertEqual(len(soup.select('.v4-opening [data-v4-concern-jump]')), 0)
        clinic = BeautifulSoup(self.get('/locations/paloura/').content, 'html.parser')
        copy = clinic.select_one('[data-v4-copy-address]')
        self.assertTrue(copy.has_attr('hidden'))
        self.assertIsNotNone(clinic.select_one('main a[href^="https://maps.app.goo.gl/"]'))

    def test_source_considerations_are_whole_published_paragraphs(self):
        source = {'html': '<h2 id="risks">Risks and limitations</h2><p>Existing approved wording.</p><h2 id="other">Other content</h2><p>Unrelated wording.</p>'}
        self.assertEqual(v4_considerations(source), [{'anchor': 'risks', 'title': 'Risks and limitations', 'text': 'Existing approved wording.'}])
        self.assertEqual(v4_considerations({'html': '<h2 id="risks">Risks</h2><p>'+'a'*501+'</p>'}), [])
        self.assertEqual(v4_considerations({'html': '<h2 id="risks">Risks</h2><ul><li>Source list</li></ul><h2 id="other">Other section</h2><p>Do not attribute this paragraph to Risks.</p>'}), [])

    def test_laser_hair_reduction_uses_the_laser_editorial_plate(self):
        self.assertEqual(v4_topic("laser-hair-reduction")["key"], "laser")
        self.assertEqual(v4_topic("hair-fall-treatment")["key"], "hair")

    def test_condition_and_missing_media_do_not_fabricate_content(self):
        from django.template.loader import render_to_string
        from home.models import ConditionPage
        page = ConditionPage(title='Source condition', slug='source-condition')
        topic = v4_topic(page)
        self.assertTrue(topic['is_condition'])
        self.assertFalse(topic['is_article'])
        html = render_to_string('home/studio_v4/reading.html', {'page': page, 'complete_article': {'html': '<h2 id="source">Source heading</h2><p>Complete approved source.</p>'}})
        self.assertIn('data-v4-scene="C01"', html)
        self.assertIn('Complete approved source.', html)
        doctor = render_to_string('home/studio_v4/doctor.html', {'complete_doctor': SimpleNamespace(name='Source doctor', photo=None, biography='', short_bio='Published short biography.', areas_of_interest='')})
        self.assertIn('Published short biography.', doctor)
        self.assertNotIn('<img', doctor)

    def test_page_family_scene_contracts(self):
        for path, markers in [('/dr-cheena-langer/', ['D01', 'D02', 'D03']),
                              ('/treatments/acne-scar-treatment/', ['T01', 'T02', 'T04']),
                              ('/blog/', ['J01', 'J02', 'J03']),
                              ('/book-appointment/', ['B01', 'B02', 'B03'])]:
            with self.subTest(path=path):
                response = self.get(path)
                self.assertEqual(response.status_code, 200)
                for marker in markers:
                    self.assertContains(response, 'data-v4-scene="'+marker+'"')

    def test_booking_policy_requires_publication_and_reads_site_settings(self):
        from home.models import SiteSettings
        from wagtail.models import Site

        policy = SiteSettings.for_site(Site.objects.get(is_default_site=True))
        policy.consultation_fee = "678.50"
        policy.currency_symbol = "â‚¹"
        policy.follow_up_days = 17
        policy.follow_up_included = True
        policy.save()

        reception = self.get('/book-appointment/')
        self.assertContains(reception, 'to confirm the consultation fee and follow-up arrangements')
        self.assertNotContains(reception, 'data-consultation-fee')
        self.assertNotContains(reception, 'within 17 days')
        self.assertNotContains(reception, 'â‚¹678.50')

        policy.studio_publish_consultation_policy = True
        policy.save(update_fields=['studio_publish_consultation_policy'])
        public = self.get('/book-appointment/')
        self.assertContains(public, 'â‚¹678.50')
        self.assertContains(public, 'One follow-up consultation for the same concern is included within 17 days.')

        policy.follow_up_included = False
        policy.save(update_fields=['follow_up_included'])
        fee_only = self.get('/book-appointment/')
        self.assertContains(fee_only, 'â‚¹678.50')
        self.assertContains(fee_only, 'Ask reception about follow-up arrangements.')
        self.assertNotContains(fee_only, 'within 17 days')

    def test_booking_and_clinic_surfaces_share_cms_schedule(self):
        from home.models import ClinicLocation

        ClinicLocation.objects.filter(slug='karan-nagar').update(
            doctor_hours='Weekday test hours\nSunday test hours',
        )
        for path in ('/', '/locations/', '/locations/karan-nagar/', '/dr-cheena-langer/', '/book-appointment/'):
            with self.subTest(path=path):
                response = self.get(path)
                self.assertContains(response, 'Weekday test hours<br>Sunday test hours')

        booking = self.get('/book-appointment/')
        self.assertNotContains(booking, 'name="patient_type"')
        self.assertNotContains(booking, 'A little help with the request')
        self.assertNotContains(booking, 'name="opd"')
        self.assertNotContains(booking, 'OPD or patient number')
        self.assertContains(booking, 'Confirm same-day doctor availability')

    def test_legacy_booking_suppresses_historical_patient_identifiers(self):
        from home.models import ExactPageLayout

        source = (
            '<form data-appointment-form><label>Name<input name="name"></label>'
            '<label>OPD<input name="opd"></label>'
            '<div data-opd-field hidden><label for="old-opd">OPD number</label>'
            '<input id="old-opd" name="opd_number"></div>'
            '<label>Patient number<input name="patient_number"></label>'
            '<label>Patient Type<select name="patient_type"></select></label></form>'
        )
        layout, _ = ExactPageLayout.objects.update_or_create(
            path='/book-appointment/', defaults={'html': source, 'enabled': True},
        )
        with patch.dict(os.environ, {'AASTHA_EDITORIAL_V37': '0'}):
            response = self.client.get('/book-appointment/')
        self.assertContains(response, 'name="name"')
        for name in ('opd', 'opd_number', 'patient_number', 'patient_type'):
            self.assertNotContains(response, f'name="{name}"')
        self.assertNotContains(response, 'data-opd-field')
        layout.refresh_from_db()
        self.assertEqual(layout.html, source)

    def test_request_keeps_existing_controller_and_honest_semantics(self):
        response = self.get('/book-appointment/')
        self.assertContains(response, 'data-appointment-form')
        self.assertContains(response, 'appointment-form-controller.js')
        self.assertContains(response, 'Review and send in WhatsApp')
        self.assertContains(response, 'Reception confirms')
        self.assertNotContains(response, 'Instant booking confirmed')

    def test_builder_and_hybrid_keep_editor_authored_sections(self):
        from home.models import TreatmentPage
        page = TreatmentPage.objects.first()
        page.layout_mode = 'builder'
        page.body = [('text', {'heading': 'Fixture builder chapter', 'body': '<p>Editor-authored replacement fixture.</p>'})]
        page.save()
        response = self.get(page.url)
        self.assertContains(response, 'Editor-authored replacement fixture.')
        self.assertNotContains(response, 'v4-reading-cover')
        page.layout_mode = 'hybrid'
        page.layout_additions = [('text', {'heading': 'Fixture hybrid chapter', 'body': '<p>Editor-authored addition fixture.</p>'})]
        page.save()
        response = self.get(page.url)
        self.assertContains(response, 'Editor-authored addition fixture.')
        self.assertContains(response, 'v4-reading-cover')
