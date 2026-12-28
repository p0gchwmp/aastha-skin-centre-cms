from __future__ import annotations

import os
from pathlib import Path
from unittest.mock import patch

from django.contrib.staticfiles import finders
from django.template.loader import get_template, render_to_string
from django.test import RequestFactory, SimpleTestCase
from wagtail.models import Page, Site
from wagtail.test.utils import WagtailPageTestCase

from home.context_processors import _env_flag
from home.management.commands.qa_cms_release import (
    EXPECTED_BLOG_PATHS,
    UNRESOLVED_TEMPLATE_PATTERN,
)
from home.models import ConditionPage, ContentIndexPage, HomePage
from home.templatetags.editorial_v37 import EDITORIAL_V37_TEMPLATES


class EditorialV37RolloutTests(SimpleTestCase):
    def test_flag_defaults_off(self):
        with patch.dict(os.environ, {}, clear=False):
            os.environ.pop("AASTHA_EDITORIAL_V37", None)
            self.assertFalse(_env_flag("AASTHA_EDITORIAL_V37"))

    def test_flag_accepts_explicit_truthy_values_only(self):
        for value in ("1", "true", "TRUE", "yes", "on"):
            with self.subTest(value=value), patch.dict(
                os.environ, {"AASTHA_EDITORIAL_V37": value}
            ):
                self.assertTrue(_env_flag("AASTHA_EDITORIAL_V37"))

        for value in ("0", "false", "off", "no", "banana"):
            with self.subTest(value=value), patch.dict(
                os.environ, {"AASTHA_EDITORIAL_V37": value}
            ):
                self.assertFalse(_env_flag("AASTHA_EDITORIAL_V37"))

    def test_asset_partial_is_empty_when_flag_is_off(self):
        markup = render_to_string(
            "home/partials/editorial_v37_assets.html",
            {"editorial_v37_enabled": False},
        )
        self.assertNotIn("editorial-v37", markup)
        self.assertNotIn("editorialVersion", markup)

    def test_asset_partial_loads_versioned_skin_when_flag_is_on(self):
        markup = render_to_string(
            "home/partials/editorial_v37_assets.html",
            {"editorial_v37_enabled": True},
        )
        for asset in (
            "editorial-v37",
            "editorial-v37-home",
            "editorial-v37-detail",
            "editorial-v37-conversion",
            "editorial-v37-shell",
            "editorial-v37-index",
        ):
            self.assertRegex(markup, rf"{asset}(?:\.[0-9a-f]+)?\.css")
        for asset in (
            "editorial-v37",
            "editorial-v37-home",
            "editorial-v37-detail",
            "editorial-v37-shell",
            "editorial-v37-index",
        ):
            self.assertRegex(markup, rf"{asset}(?:\.[0-9a-f]+)?\.js")
        self.assertIn("editorialVersion='37'", markup)
        self.assertIn("Cormorant Garamond", markup)
        self.assertIn("fonts/cormorant-garamond-latin", markup)
        self.assertIn("Manrope", markup)
        self.assertIn("fonts/manrope-latin-variable", markup)

    def test_editorial_assets_exist_and_are_scoped(self):
        assets = {
            "css/editorial-v37.css": "html.editorial-v37",
            "css/editorial-v37-home.css": "html.editorial-v37",
            "css/editorial-v37-detail.css": "html.editorial-v37",
            "css/editorial-v37-conversion.css": "html.editorial-v37",
            "css/editorial-v37-shell.css": "html.editorial-v37",
            "css/editorial-v37-index.css": "html.editorial-v37",
            "js/editorial-v37.js": 'classList.contains("editorial-v37")',
            "js/editorial-v37-home.js": 'classList.contains("editorial-v37")',
            "js/editorial-v37-detail.js": 'classList.contains("editorial-v37")',
            "js/editorial-v37-shell.js": 'classList.contains("editorial-v37")',
            "js/editorial-v37-index.js": 'classList.contains("editorial-v37")',
        }
        for path, scope in assets.items():
            with self.subTest(path=path):
                file_path = finders.find(path)
                self.assertTrue(file_path)
                source = Path(file_path).read_text(encoding="utf-8")
                self.assertIn(scope, source)

        css = Path(finders.find("css/editorial-v37.css")).read_text(encoding="utf-8")
        detail_css = Path(finders.find("css/editorial-v37-detail.css")).read_text(encoding="utf-8")
        shell_js = Path(finders.find("js/editorial-v37-shell.js")).read_text(encoding="utf-8")
        self.assertIn("prefers-reduced-motion", css)
        self.assertIn("clinical-result", css)
        self.assertIn("prefers-reduced-motion", detail_css)
        self.assertIn("Find your route", shell_js)
        self.assertIn("Book consultation", shell_js)
        self.assertIn("data-v37-explore-trigger", shell_js)
        motion_source = (Path(__file__).resolve().parents[1] / "frontend" / "src" / "motion-runtime.js").read_text(encoding="utf-8")
        self.assertIn('from "motion"', motion_source)
        self.assertIn("prefers-reduced-motion", motion_source)

    def test_homepage_switch_preserves_legacy_renderer_as_rollback(self):
        root = Path(__file__).resolve().parents[1] / "home" / "templates" / "home"
        source = (root / "home_page.html").read_text(encoding="utf-8")
        self.assertIn("{% if editorial_v37_enabled %}", source)
        self.assertIn('home/editorial_v37/homepage.html', source)
        self.assertIn("{% exact_page_main as exact_main %}", source)
        self.assertIn("premium-minimal-preview.js", source)
        self.assertIn("{% if not editorial_v37_enabled %}", source)

    def test_flexible_renderer_keeps_legacy_fallback_for_unmigrated_routes(self):
        root = Path(__file__).resolve().parents[1] / "home" / "templates" / "home"
        source = (root / "flexible_page.html").read_text(encoding="utf-8")
        self.assertIn("editorial_v37_template_for page", source)
        self.assertIn("editorial_v37_enabled and editorial_v37_template", source)
        self.assertIn("{% exact_page_main as exact_main %}", source)
        self.assertIn("exact_page_with_editor_sections", source)

    def test_content_indexes_use_editorial_directory_when_enabled(self):
        root = Path(__file__).resolve().parents[1] / "home" / "templates" / "home"
        source = (root / "content_index_page.html").read_text(encoding="utf-8")
        directory = (root / "editorial_v37" / "index.html").read_text(encoding="utf-8")
        self.assertIn("{% if editorial_v37_enabled %}", source)
        self.assertIn('home/editorial_v37/index.html', source)
        self.assertIn("data-v37-directory-search", directory)
        self.assertIn("data-v37-directory-card", directory)
        self.assertIn("data-v37-directory-has-published-entries", directory)
        self.assertIn("{% pageurl entry %}", directory)

    def test_directory_search_empty_state_requires_published_entries(self):
        root = Path(__file__).resolve().parents[1] / "home"
        script = (root / "static" / "js" / "editorial-v37-index.js").read_text(
            encoding="utf-8"
        )
        self.assertIn(
            "hasPublishedEntries && cards.length > 0 && visible === 0",
            " ".join(script.split()),
        )

    def test_priority_routes_have_dedicated_editorial_templates(self):
        expected = {
            "acne-treatment",
            "acne-scar-treatment",
            "pigmentation-treatment",
            "melasma-treatment",
            "fungal-infection-treatment",
            "hair-fall-treatment",
            "hair-transplant",
            "laser-hair-reduction",
            "botulinum-toxin-dermal-fillers",
            "book-appointment",
            "contact",
            "dr-cheena-langer",
            "karan-nagar",
            "paloura",
        }
        self.assertTrue(expected.issubset(EDITORIAL_V37_TEMPLATES))
        for slug in expected:
            with self.subTest(slug=slug):
                template_name = EDITORIAL_V37_TEMPLATES[slug]
                self.assertIsNotNone(get_template(template_name))

    def test_migrated_templates_use_production_routes_and_keep_cms_tail(self):
        root = Path(__file__).resolve().parents[1] / "home" / "templates" / "home" / "editorial_v37"
        templates = [
            root / "doctor.html",
            root / "clinic.html",
            root / "booking.html",
            root / "contact.html",
            root / "treatments" / "acne-treatment.html",
            root / "treatments" / "acne-scar-treatment.html",
            root / "treatments" / "pigmentation-treatment.html",
            root / "treatments" / "melasma-treatment.html",
            root / "treatments" / "fungal-infection-treatment.html",
            root / "treatments" / "hair-fall-treatment.html",
            root / "treatments" / "hair-transplant.html",
            root / "treatments" / "laser-hair-reduction.html",
            root / "treatments" / "botulinum-toxin-dermal-fillers.html",
        ]
        for template_path in templates:
            source = template_path.read_text(encoding="utf-8")
            with self.subTest(template=template_path.name):
                self.assertNotIn("/concept/", source)
                self.assertIn("home/editorial_v37/partials/cms_tail.html", source)
                self.assertIn('id="main-content"', source)
                self.assertIn("v37-detail", source)

    def test_booking_template_preserves_whatsapp_form_contract(self):
        root = Path(__file__).resolve().parents[1] / "home" / "templates" / "home" / "editorial_v37"
        source = (root / "booking.html").read_text(encoding="utf-8")
        from django.template.loader import render_to_string
        self.assertIn('{% include "home/partials/appointment_form.html" %}',source)
        source=render_to_string('home/partials/appointment_form.html')
        for contract in (
            "data-appointment-form",
            'name="name"',
            'name="mobile"',
            'name="clinic"',
            'name="concern"',
            'name="date"',
            'name="time"',
            'name="consent"',
            "data-appointment-date",
            "data-form-status",
            "Continue on WhatsApp",
        ):
            with self.subTest(contract=contract):
                self.assertIn(contract, source)
        self.assertNotIn('name="patient_type"', source)
        self.assertNotIn('name="opd"', source)

    def test_editorial_homepage_uses_production_routes_and_restored_care_story(self):
        root = Path(__file__).resolve().parents[1] / "home" / "templates" / "home"
        source = (root / "editorial_v37" / "homepage.html").read_text(encoding="utf-8")
        self.assertNotIn("/concept/", source)
        self.assertIn('/treatments/acne-treatment/', source)
        self.assertIn('/dr-cheena-langer/', source)
        self.assertIn('/book-appointment/', source)
        self.assertIn('id="approach"', source)
        self.assertIn('class="process-stage"', source)
        self.assertIn("The treatment should follow the diagnosis.", source)
        self.assertIn("Educational navigation only", source)

    def test_editorial_templates_avoid_prohibited_marketing_claims(self):
        root = Path(__file__).resolve().parents[1] / "home" / "templates" / "home" / "editorial_v37"
        sources = [path.read_text(encoding="utf-8").lower() for path in root.rglob("*.html")]
        combined = "\n".join(sources)
        for prohibited in ("best dermatologist", "no. 1", "number 1", "guaranteed", "100% success"):
            with self.subTest(prohibited=prohibited):
                self.assertNotIn(prohibited, combined)


    def test_editorial_interaction_parity_contracts_are_retained(self):
        root = Path(__file__).resolve().parents[1]
        home_js = (root / "home" / "static" / "js" / "editorial-v37-home.js").read_text(encoding="utf-8")
        detail_js = (root / "home" / "static" / "js" / "editorial-v37-detail.js").read_text(encoding="utf-8")
        shell_js = (root / "home" / "static" / "js" / "editorial-v37-shell.js").read_text(encoding="utf-8")
        home_css = (root / "home" / "static" / "css" / "editorial-v37-home.css").read_text(encoding="utf-8")
        detail_css = (root / "home" / "static" / "css" / "editorial-v37-detail.css").read_text(encoding="utf-8")
        shell_css = (root / "home" / "static" / "css" / "editorial-v37-shell.css").read_text(encoding="utf-8")
        motion = (root / "frontend" / "src" / "motion-runtime.js").read_text(encoding="utf-8")

        for key in ("ArrowRight", "ArrowLeft", "Home", "End"):
            with self.subTest(surface="treatment-rail", key=key):
                self.assertIn(key, home_js)

        for contract in (
            'rail.setAttribute("role", "region")',
            'rail.setAttribute("aria-label", "Treatment library")',
            'item.setAttribute("role", "tab")',
            'panel.setAttribute("role", "tabpanel")',
            'nav.setAttribute("role", "tablist")',
            'aria-current", "location"',
            "IntersectionObserver",
        ):
            with self.subTest(contract=contract):
                self.assertTrue(
                    contract in home_js or contract in detail_js or contract in shell_js
                )

        self.assertIn("text-wrap: balance", home_css)
        self.assertIn("text-wrap: pretty", detail_css)
        self.assertIn("scroll-margin-top", home_css)
        self.assertIn(":focus-visible", detail_css)
        self.assertIn('[aria-current="location"]', shell_css)
        self.assertIn(".v37-accordion details", motion)
        self.assertIn('detail: { target: panel, kind: "swap" }', detail_js)

    def test_base_template_excludes_legacy_premium_runtime_when_v37_is_enabled(self):
        root = Path(__file__).resolve().parents[1]
        source = (root / "aastha_cms" / "templates" / "base.html").read_text(
            encoding="utf-8"
        )
        self.assertGreaterEqual(source.count("{% if not editorial_v37_enabled %}"), 3)
        self.assertIn("premium-system-v11.css", source)
        self.assertIn("premium-system-v11.js", source)
        self.assertIn("pastel_clay_sprite.html", source)

        css_guard = source.index("{% if not editorial_v37_enabled %}")
        css_asset = source.index("premium-v3-preview.css")
        self.assertLess(css_guard, css_asset)

        js_guard = source.rindex("{% if not editorial_v37_enabled %}")
        js_asset = source.index("premium-v3-preview.js")
        self.assertLess(js_guard, js_asset)

    def test_specialised_templates_keep_parent_extra_head(self):
        root = Path(__file__).resolve().parents[1] / "home" / "templates" / "home"
        for filename in ("blog_page.html", "doctor_page.html", "clinic_page.html"):
            source = (root / filename).read_text(encoding="utf-8")
            with self.subTest(filename=filename):
                self.assertIn("{{ block.super }}", source)


class ConditionsDirectoryEmptyStateTests(WagtailPageTestCase):
    def setUp(self):
        root = Page.get_first_root_node()
        self.home = HomePage.objects.first()
        if self.home is None:
            self.home = HomePage(title="Home", slug="conditions-empty-state-home")
            root.add_child(instance=self.home)
        site = Site.objects.filter(is_default_site=True).first()
        if site is None:
            Site.objects.create(
                hostname="testserver",
                root_page=self.home,
                is_default_site=True,
            )
        else:
            site.hostname = "testserver"
            site.root_page = self.home
            site.save(update_fields=["hostname", "root_page"])
        self.conditions = ContentIndexPage(
            title="Conditions",
            slug="conditions-empty-state",
            index_kind="conditions",
        )
        self.home.add_child(instance=self.conditions)
        self.conditions.save_revision().publish()

    def test_empty_conditions_directory_uses_public_copy_with_or_without_v37(self):
        for flag in ("0", "1"):
            with self.subTest(editorial_v37=flag), patch.dict(
                os.environ, {"AASTHA_EDITORIAL_V37": flag}
            ):
                response = self.client.get(self.conditions.url)

            self.assertEqual(response.status_code, 200)
            self.assertContains(response, "No condition guides are currently available.")
            self.assertContains(
                response,
                "request a dermatology consultation for individual assessment.",
            )
            self.assertNotContains(response, "Add or publish")
            self.assertNotContains(response, "from the admin")

    def test_context_counts_only_live_public_children(self):
        request = RequestFactory().get(self.conditions.url)
        self.assertFalse(self.conditions.get_context(request)["has_published_entries"])

        draft = ConditionPage(title="Draft condition", slug="draft-condition")
        self.conditions.add_child(instance=draft)
        draft.live = False
        draft.save(update_fields=["live"])
        self.assertFalse(self.conditions.get_context(request)["has_published_entries"])

        published = ConditionPage(
            title="Published condition",
            slug="published-condition",
        )
        self.conditions.add_child(instance=published)
        published.save_revision().publish()
        self.assertTrue(self.conditions.get_context(request)["has_published_entries"])


class EditorialV37ReleaseQaContractTests(SimpleTestCase):
    def test_template_token_detector_ignores_normal_javascript_braces(self):
        normal_javascript = (
            "<script>const state={open:true}; "
            "function close(){ return {ok:true}; }}</script>"
        )
        self.assertIsNone(UNRESOLVED_TEMPLATE_PATTERN.search(normal_javascript))
        self.assertIsNotNone(
            UNRESOLVED_TEMPLATE_PATTERN.search("{{ consultation_fee }}")
        )
        self.assertIsNotNone(
            UNRESOLVED_TEMPLATE_PATTERN.search("{% static 'x.css' %}")
        )

    def test_acne_editorial_template_preserves_educational_blog_graph(self):
        root = (
            Path(__file__).resolve().parents[1]
            / "home"
            / "templates"
            / "home"
            / "editorial_v37"
            / "treatments"
            / "acne-treatment.html"
        )
        source = root.read_text(encoding="utf-8")
        for path in EXPECTED_BLOG_PATHS:
            with self.subTest(path=path):
                self.assertIn(f'href="{path}"', source)

    def test_booking_runtime_uses_current_appointment_controller(self):
        root = Path(__file__).resolve().parents[1]
        base = (root / "aastha_cms" / "templates" / "base.html").read_text(
            encoding="utf-8"
        )
        self.assertIn("appointment-form-controller.js", base)


class EditorialV37AdminInsightsTests(SimpleTestCase):
    def test_staff_insights_surface_is_admin_only(self):
        root = Path(__file__).resolve().parents[1]
        hooks = (root / "home" / "wagtail_hooks.py").read_text(encoding="utf-8")
        template = (root / "home" / "templates" / "home" / "admin" / "website_insights.html").read_text(encoding="utf-8")
        css = (root / "home" / "static" / "css" / "website-insights.css").read_text(encoding="utf-8")
        self.assertIn("@require_admin_access", hooks)
        self.assertIn("website-insights/", hooks)
        self.assertIn("Website insights", template)
        self.assertIn("no fabricated analytics", template)
        self.assertIn("insights-shell", css)


class EditorialV37UiIslandTests(SimpleTestCase):
    def test_react_islands_are_isolated_and_progressive(self):
        root = Path(__file__).resolve().parents[1]
        package = (root / "frontend" / "package.json").read_text(encoding="utf-8")
        vite = (root / "frontend" / "vite.config.js").read_text(encoding="utf-8")
        kokonut = (root / "frontend" / "src" / "kokonut-explore.jsx").read_text(encoding="utf-8")
        bklit = (root / "frontend" / "src" / "bklit-insights.jsx").read_text(encoding="utf-8")
        shell = (root / "home" / "static" / "js" / "editorial-v37-shell.js").read_text(encoding="utf-8")
        build = (root / "build.sh").read_text(encoding="utf-8")
        artifact_builder = (root / "tools" / "build_release_artifact.py").read_text(encoding="utf-8")
        admin = (root / "home" / "templates" / "home" / "admin" / "website_insights.html").read_text(encoding="utf-8")

        self.assertIn('"motion": "13.4.0"', package)
        self.assertIn('"react": "19.2.0"', package)
        self.assertIn('"motion-runtime"', vite)
        self.assertIn('"kokonut-explore"', vite)
        self.assertIn('"bklit-insights"', vite)
        self.assertIn("Kokonut UI Action Search Bar", kokonut)
        self.assertIn("window.AasthaKokonutExplore", kokonut)
        self.assertIn("Bklit UI", bklit)
        self.assertIn("data-bklit-clinical-mix", admin)
        self.assertIn('import("/assets/ui/kokonut-explore.js")', shell)
        self.assertIn("tools/build_release_artifact.py", build)
        self.assertIn('run(npm, "--prefix", "frontend", "run", "build")', artifact_builder)

    def test_bklit_island_remains_admin_only(self):
        root = Path(__file__).resolve().parents[1]
        public_templates = root / "home" / "templates" / "home" / "editorial_v37"
        combined = "\n".join(
            path.read_text(encoding="utf-8")
            for path in public_templates.rglob("*.html")
        )
        self.assertNotIn("bklit-insights.js", combined)
        self.assertNotIn("data-bklit-clinical-mix", combined)


    def test_v4_art_direction_overhaul_and_preserved_prototypes(self):
        root = Path(__file__).resolve().parents[1]
        v4_tpl = (root / "home" / "templates" / "home" / "editorial_v37" / "prototype_v4.html").read_text(encoding="utf-8")
        v4_css = (root / "home" / "static" / "css" / "editorial-v37-v4.css").read_text(encoding="utf-8")
        v4_js = (root / "home" / "static" / "js" / "editorial-v37-v4.js").read_text(encoding="utf-8")
        ofl = (root / "home" / "static" / "fonts" / "OFL-LICENSES.txt").read_text(encoding="utf-8")

        self.assertNotIn("visual-cues/", v4_tpl)
        for expected in (
            "Dr. Cheena Langer",
            "9538",
            "11:00 AM–3:00 PM",
            "6:00 PM–8:00 PM",
            "₹500",
            "data-v4-shell",
            "data-v4-lens-tab",
            "data-v4-concern-tab",
            "data-v4-folio-rail",
        ):
            with self.subTest(v4_tpl_contract=expected):
                self.assertIn(expected, v4_tpl)

        for token in (
            "#F7F4ED",
            "#E9E0D5",
            "#E8C8BC",
            "#D4DDD2",
            "#722C46",
            "#292425",
            "Newsreader",
            "Instrument Serif",
            "Plus Jakarta Sans",
        ):
            with self.subTest(v4_css_token=token):
                self.assertIn(token, v4_css)

        self.assertIn("SIL OPEN FONT LICENSE", ofl)
        self.assertIn("CONCERN_SPREADS", v4_js)

        for preserved in (
            "prototype_v3.html",
            "prototype_living_skin.html",
            "prototype_direction1.html",
            "prototype_direction2.html",
            "homepage.html",
        ):
            with self.subTest(preserved=preserved):
                self.assertTrue((root / "home" / "templates" / "home" / "editorial_v37" / preserved).exists())
