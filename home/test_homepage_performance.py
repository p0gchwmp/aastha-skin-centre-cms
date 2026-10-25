from pathlib import Path

from django.test import SimpleTestCase


class HomepagePerformanceContracts(SimpleTestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        root = Path(__file__).resolve().parents[1]
        cls.home_page = (root / "home" / "templates" / "home" / "home_page.html").read_text(
            encoding="utf-8"
        )
        cls.homepage = (
            root / "home" / "templates" / "home" / "editorial_v37" / "homepage.html"
        ).read_text(encoding="utf-8")
        cls.styles = (
            root / "home" / "static" / "css" / "editorial-v37-home.css"
        ).read_text(encoding="utf-8")
        cls.assets = (
            root / "home" / "templates" / "home" / "partials" / "editorial_v37_assets.html"
        ).read_text(encoding="utf-8")

    def test_preload_matches_the_rendered_responsive_hero_candidates(self):
        self.assertIn('as="image"', self.home_page)
        self.assertIn("max-596x900 format-webp", self.home_page)
        self.assertIn("imagesrcset=\"{{ homepage_hero_sm.url }} 420w, {{ homepage_hero_lg.url }} 596w\"", self.home_page)
        self.assertIn('imagesizes="(max-width: 780px) calc(100vw - 28px), 40vw"', self.home_page)
        self.assertIn("max-596x900 format-webp", self.homepage)
        self.assertIn('srcset="{{ homepage_hero_sm.url }} 420w, {{ homepage_hero_lg.url }} 596w"', self.homepage)
        self.assertNotIn("personalised-plan", self.home_page)
        self.assertNotIn("personalised-plan", self.homepage)

    def test_homepage_has_real_media_fallback_and_reserved_image_dimensions(self):
        self.assertIn("active_doctors.0.photo", self.home_page)
        self.assertIn("active_doctors.0.photo", self.homepage)
        self.assertIn("images/professional/hero-care.svg", self.homepage)
        self.assertIn("format-webp", self.homepage)
        self.assertIn('width="{{ homepage_hero_lg.width }}"', self.homepage)
        self.assertIn('height="{{ homepage_hero_lg.height }}"', self.homepage)
        self.assertIn("Dermatology,</span> <em>with clarity.", self.homepage)
        self.assertIn('loading="eager"', self.homepage)
        self.assertIn('fetchpriority="high"', self.homepage)

    def test_homepage_does_not_promote_unapproved_visual_cue_sources(self):
        self.assertNotIn("images/visual-cue-sources", self.homepage)
        self.assertIn("v37-chapter-mark", self.homepage)
        self.assertIn("v37-pin-glyph", self.homepage)

    def test_prototype_keeps_the_large_visual_slot_stable_on_mobile(self):
        self.assertIn("min-height: 620px", self.styles)
        self.assertIn("height: 620px !important", self.styles)
        self.assertIn("min-height: 470px", self.styles)
        self.assertIn("height: 470px !important", self.styles)
        self.assertIn("prefers-reduced-motion: reduce", self.styles)

    def test_v37_uses_local_critical_fonts(self):
        self.assertIn("fonts/cormorant-garamond-latin.woff2", self.assets)
        self.assertIn("fonts/manrope-latin-variable.woff2", self.assets)
        self.assertNotIn("fonts.googleapis.com", self.assets)
        self.assertIn('page.content_type.model != "homepage"', self.assets)
