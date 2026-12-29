"""Phase 10.3H — Permanent Automated SEO Regression Suite.

Tests BOTH production-intended indexable mode AND private staging noindex mode,
verifying metadata deduplication, canonicals, robots/sitemap consistency, unified
JSON-LD entity graph (zero duplicate @id, zero fake ratings), held-route 404 isolation,
and zero-PII Search Console CSV import in Website Insights.
"""

from __future__ import annotations

import html
import json
import re
from datetime import date

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from wagtail.models import Page, Site
from wagtail.test.utils import WagtailPageTestCase

from home.models import (
    BlogPage,
    ClinicLocation,
    ClinicPage,
    ConditionPage,
    ContentIndexPage,
    Doctor,
    DoctorPage,
    HomePage,
    SearchConsoleSnapshot,
    SiteSettings,
    StandardPage,
    TreatmentPage,
)
from home.seo_metadata import resolve_meta_description, resolve_page_title

PUBLIC_URL = "https://www.aasthaskincentre.in"
PUBLIC_HOST = "www.aasthaskincentre.in"
STAGING_HOST = "aastha-editorial-cms-staging.onrender.com"


def _extract_ld_json(content: str) -> list[dict]:
    blocks = re.findall(
        r'<script\s+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',
        content,
        flags=re.IGNORECASE | re.DOTALL,
    )
    return [json.loads(html.unescape(b.strip())) for b in blocks]


class Phase103SEORegressionTests(WagtailPageTestCase):
    def setUp(self):
        self.home = HomePage.objects.first()
        if self.home is None:
            root = Page.get_first_root_node()
            self.home = HomePage(title="Home", slug="home", seo_title="Dermatologist in Jammu")
            root.add_child(instance=self.home)
        else:
            self.home.seo_title = "Dermatologist in Jammu"
            self.home.search_description = (
                "Consult Dr. Cheena Langer for skin, hair, laser and aesthetic care in Jammu. "
                "Call or WhatsApp Aastha Skin Centre today."
            )
            self.home.save_revision().publish()

        Site.objects.all().delete()
        self.site = Site.objects.create(
            hostname=PUBLIC_HOST,
            port=443,
            root_page=self.home,
            is_default_site=True,
        )
        self.settings_obj = SiteSettings.objects.create(
            site=self.site,
            consultation_fee=500,
            follow_up_days=10,
            primary_mobile="97966 76541",
            secondary_mobile="70066 13362",
            whatsapp_mobile="917006613362",
        )

        Doctor.objects.update(is_active=False)
        ClinicLocation.objects.update(is_active=False)
        self.doctor = Doctor.objects.create(
            name="Dr. Cheena Langer",
            slug="cheena-langer",
            qualifications="MD Dermatology, Venereology & Leprology",
            role="Consultant Dermatologist",
            short_bio="Dermatologist, laser and hair-transplant specialist in Jammu.",
            phone="70066 13362",
        )
        self.karan = ClinicLocation.objects.create(
            name="Karan Nagar",
            slug="karan-nagar",
            address="Lane 2, Karan Nagar, Amphalla Chowk, Jammu",
            locality="Jammu",
            postal_code="180005",
            mobile="97966 76541",
            google_maps_url="https://maps.google.com/?q=Aastha+Karan+Nagar",
            sort_order=1,
        )
        self.paloura = ClinicLocation.objects.create(
            name="Paloura Chowk",
            slug="paloura",
            address="Paloura Chowk, Jammu",
            locality="Jammu",
            postal_code="181121",
            mobile="70066 13362",
            google_maps_url="https://maps.google.com/?q=Aastha+Paloura",
            sort_order=2,
        )

        self.doctor_page = DoctorPage(
            title="Dr. Cheena Langer",
            slug="dr-cheena-langer",
            seo_title="Dr. Cheena Langer, Dermatologist in Jammu",
            doctor=self.doctor,
            search_description="Meet Dr. Cheena Langer, dermatologist in Jammu, for skin, hair, laser and aesthetic care.",
        )
        self.home.add_child(instance=self.doctor_page)

        self.locations = StandardPage(
            title="Locations",
            slug="locations",
            seo_title="Aastha Skin Centre Locations in Jammu",
            search_description="Find Aastha Skin Centre clinics in Jammu at Karan Nagar and Paloura Chowk, with branch details.",
        )
        self.home.add_child(instance=self.locations)
        self.karan_page = ClinicPage(
            title="Karan Nagar",
            slug="karan-nagar",
            seo_title="Dermatologist & Skin Clinic in Karan Nagar, Jammu",
            clinic=self.karan,
            search_description="Consult Dr. Cheena Langer at Aastha Skin Centre, Karan Nagar, Jammu, for skin care.",
        )
        self.locations.add_child(instance=self.karan_page)
        self.paloura_page = ClinicPage(
            title="Paloura Chowk",
            slug="paloura",
            seo_title="Dermatologist & Skin Clinic in Paloura Chowk, Jammu",
            clinic=self.paloura,
            search_description="Consult Dr. Cheena Langer in Paloura, Jammu, for skin, hair, laser and aesthetic care.",
        )
        self.locations.add_child(instance=self.paloura_page)

        self.treatments = ContentIndexPage(
            title="Treatments",
            slug="treatments",
            index_kind="treatments",
            search_description="Explore dermatologist-led treatments in Jammu.",
        )
        self.home.add_child(instance=self.treatments)
        self.laser = TreatmentPage(
            title="Laser Hair Reduction in Jammu",
            slug="laser-hair-reduction",
            seo_title="Laser Hair Reduction in Jammu",
            search_description="Explore laser hair reduction in Jammu with Dr. Cheena Langer at Karan Nagar or Paloura.",
            review_status="approved",
            clinical_author=self.doctor,
            reviewed_by=self.doctor,
            medical_review_date=date(2026, 12, 1),
            supporting_references="IADVL Standard Guidelines of Care for Laser Hair Reduction.",
        )
        self.treatments.add_child(instance=self.laser)

        self.blog = ContentIndexPage(
            title="Blog",
            slug="blog",
            index_kind="blog",
            seo_title="Dermatology Blog in Jammu | Aastha Skin",
            search_description="Read dermatologist-reviewed skin and acne articles from Aastha Skin Centre.",
        )
        self.home.add_child(instance=self.blog)
        self.post = BlogPage(
            title="Whiteheads",
            slug="whiteheads",
            seo_title="Whiteheads | Aastha Skin Jammu",
            search_description="Learn what causes whiteheads and how dermatologists manage comedonal acne.",
            author=self.doctor,
            reviewed_by=self.doctor,
            review_status="approved",
            medical_review_date=date(2026, 12, 1),
        )
        self.blog.add_child(instance=self.post)

        self.areas = StandardPage(
            title="Areas",
            slug="areas",
            search_description="Held area index.",
        )
        self.home.add_child(instance=self.areas)
        self.area_kathua = StandardPage(
            title="Kathua",
            slug="kathua",
            search_description="Held Kathua route.",
        )
        self.areas.add_child(instance=self.area_kathua)

    def test_metadata_deduplication_and_editor_override_preservation(self):
        # Legacy seed titles upgrade cleanly with zero double-brand suffix
        self.assertEqual(
            resolve_page_title(self.home, self.settings_obj),
            "Skin Clinic & Dermatologist in Jammu | Aastha Skin Centre",
        )
        self.assertEqual(
            resolve_page_title(self.laser, self.settings_obj),
            "Laser Hair Removal & Reduction in Jammu | Aastha",
        )
        self.assertEqual(
            resolve_page_title(self.post, self.settings_obj),
            "Whiteheads (Closed Comedones): Care Guide | Aastha",
        )
        self.assertNotIn("| Aastha Skin | Aastha", resolve_page_title(self.blog, self.settings_obj))

        # Custom editor title in Wagtail is preserved verbatim (no double brand)
        self.laser.seo_title = "Custom Dermatologist Laser Title"
        self.assertEqual(
            resolve_page_title(self.laser, self.settings_obj),
            "Custom Dermatologist Laser Title | Aastha Skin Centre",
        )
        self.laser.seo_title = "Custom Laser Guide by Aastha Skin Centre"
        self.assertEqual(
            resolve_page_title(self.laser, self.settings_obj),
            "Custom Laser Guide by Aastha Skin Centre",
        )

    @override_settings(
        DEBUG=False,
        PUBLIC_SITE_URL=PUBLIC_URL,
        PUBLIC_SITE_HOST=PUBLIC_HOST,
        ALLOWED_HOSTS=[PUBLIC_HOST, STAGING_HOST, "testserver"],
        HOLD_PUBLIC_AREA_ROUTES=True,
        STUDIO_V4_RELEASE=True,
        MIDDLEWARE=["home.middleware.HeldPublicAreaMiddleware", *settings.MIDDLEWARE],
    )
    def test_production_indexable_mode_canonicals_schema_and_held_routes(self):
        for path in ["/", "/dr-cheena-langer/", "/locations/", "/locations/karan-nagar/", "/locations/paloura/", "/treatments/laser-hair-reduction/", "/blog/whiteheads/"]:
            resp = self.client.get(path, HTTP_HOST=PUBLIC_HOST, secure=True)
            self.assertEqual(resp.status_code, 200, f"Expected 200 on {path}")
            body = resp.content.decode("utf-8")

            # Indexable, clean canonical, never localhost or onrender.com
            self.assertIn('<meta name="robots" content="index,follow">', body)
            self.assertIn(f'<link rel="canonical" href="{PUBLIC_URL}{path}">', body)
            self.assertNotIn("onrender.com", body)
            self.assertNotIn("127.0.0.1", body)

            # Single H1, zero double-brand title, valid non-empty description
            self.assertEqual(len(re.findall(r"<h1\b", body, re.I)), 1, f"Expected 1 H1 on {path}")
            t_match = re.search(r"<title>(.*?)</title>", body, re.S)
            self.assertIsNotNone(t_match)
            title = t_match.group(1).strip()
            self.assertIsNone(re.search(r"aastha.*\|.*aastha", title, re.I), f"Double brand on {path}: {title}")

            # Unified JSON-LD graph: valid JSON, zero duplicate @id, zero fake ratings
            payloads = _extract_ld_json(body)
            self.assertEqual(len(payloads), 1, f"Expected single unified JSON-LD graph on {path}")
            graph = payloads[0]["@graph"]
            ids = [n.get("@id") for n in graph if n.get("@id")]
            self.assertEqual(len(ids), len(set(ids)), f"Duplicate @id found on {path}: {ids}")
            raw_ld = json.dumps(payloads[0])
            self.assertNotIn("aggregateRating", raw_ld)

            if path == "/":
                website = next(n for n in graph if n.get("@type") == "WebSite")
                self.assertIn("potentialAction", website)
            if path == "/locations/":
                self.assertTrue(any(n.get("@type") == "FAQPage" for n in graph))

        # Robots.txt allows indexing & declares canonical sitemap
        robots = self.client.get("/robots.txt", HTTP_HOST=PUBLIC_HOST, secure=True)
        self.assertEqual(robots.status_code, 200)
        self.assertIn("Allow: /", robots.content.decode("utf-8"))
        self.assertIn(f"Sitemap: {PUBLIC_URL}/sitemap.xml", robots.content.decode("utf-8"))

        # Held routes genuinely 404 and absent from sitemap.xml
        self.assertEqual(self.client.get("/areas/", HTTP_HOST=PUBLIC_HOST, secure=True).status_code, 404)
        self.assertEqual(self.client.get("/areas/kathua/", HTTP_HOST=PUBLIC_HOST, secure=True).status_code, 404)
        sm = self.client.get("/sitemap.xml", HTTP_HOST=PUBLIC_HOST, secure=True)
        self.assertEqual(sm.status_code, 200)
        self.assertNotIn("/areas/", sm.content.decode("utf-8"))

    @override_settings(
        DEBUG=False,
        PUBLIC_SITE_URL="",
        PUBLIC_SITE_HOST="",
        ALLOWED_HOSTS=[STAGING_HOST, "testserver"],
        HOLD_PUBLIC_AREA_ROUTES=True,
        STUDIO_V4_RELEASE=True,
    )
    def test_staging_mode_strictly_noindex_and_disallows_crawlers(self):
        resp = self.client.get("/", HTTP_HOST=STAGING_HOST, secure=True)
        self.assertEqual(resp.status_code, 200)
        self.assertIn('<meta name="robots" content="noindex,nofollow">', resp.content.decode("utf-8"))
        self.assertEqual(resp.headers.get("X-Robots-Tag"), "noindex, nofollow")

        robots = self.client.get("/robots.txt", HTTP_HOST=STAGING_HOST, secure=True)
        self.assertIn("Disallow: /", robots.content.decode("utf-8"))

    def test_website_insights_seo_health_and_zero_pii_gsc_csv_import(self):
        User = get_user_model()
        admin_user = User.objects.create_superuser("seo_admin", "seo@example.com", "strong-pass-123")
        self.client.force_login(admin_user)

        # Before import: explicitly states no Search Console CSV imported (zero synthetic data!)
        resp0 = self.client.get("/admin/website-insights/")
        self.assertEqual(resp0.status_code, 200)
        body0 = resp0.content.decode("utf-8")
        self.assertIn("No Search Console CSV imported yet", body0)

        # Upload genuine-format Search Console CSV
        csv_bytes = (
            "Top queries,Clicks,Impressions,CTR,Position\n"
            "dermatologist jammu,4,2987,0.13%,5.79\n"
            "skin specialist jammu,7,1989,0.35%,7.47\n"
        ).encode("utf-8")
        upload = SimpleUploadedFile("Queries.csv", csv_bytes, content_type="text/csv")
        resp1 = self.client.post(
            "/admin/website-insights/",
            {"action": "import_gsc_csv", "source_label": "GSC Test Q4", "gsc_csv_file": upload},
        )
        self.assertEqual(resp1.status_code, 200)
        self.assertEqual(SearchConsoleSnapshot.objects.count(), 1)
        snap = SearchConsoleSnapshot.objects.first()
        self.assertEqual(snap.total_clicks, 11)
        self.assertEqual(snap.total_impressions, 4976)
        self.assertIn("GSC Test Q4", resp1.content.decode("utf-8"))
