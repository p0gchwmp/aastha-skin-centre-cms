"""Phase 10.2A — Hosted Staging Compatibility & Security Safeguard Tests."""

from __future__ import annotations

import base64
import json
from pathlib import Path

from django.test import RequestFactory, TestCase, override_settings

from home.context_processors import site_collections
from home.middleware import StagingAccessRestrictionMiddleware, StudioV4ClinicalAssetHoldMiddleware
from home.studio_v4_contextual_media import (
    DEFAULT_CONTEXTUAL_PHOTO_DIR,
    PHOTOS,
    WIDTHS,
    contextual_photo,
    contextual_photos_enabled,
)


class Phase102AHostedCompatibilityTests(TestCase):
    def test_all_packaged_contextual_photos_and_provenance_exist_without_audit_artifacts(self):
        self.assertTrue(DEFAULT_CONTEXTUAL_PHOTO_DIR.is_dir())
        missing = [
            f"{k}-{w}.webp"
            for k in PHOTOS
            for w in WIDTHS
            if not (DEFAULT_CONTEXTUAL_PHOTO_DIR / f"{k}-{w}.webp").is_file()
        ]
        self.assertEqual(missing, [], f"Missing packaged contextual photos: {missing[:5]}")
        prov_path = Path(__file__).resolve().parents[1] / "docs/STUDIO_V4_CONTEXTUAL_PHOTO_PROVENANCE.json"
        self.assertTrue(prov_path.is_file())
        parsed = json.loads(prov_path.read_text(encoding="utf-8"))
        self.assertTrue(bool(parsed))

    @override_settings(
        STUDIO_V4_RELEASE=True,
        STUDIO_V4_PREMIUM_MOTION=True,
        STUDIO_V4_PREMIUM_REVIEW=False,
        ALLOWED_HOSTS=["aastha-editorial-cms-staging.onrender.com", "testserver"],
    )
    def test_hosted_motion_flag_enables_studio_v4_premium_on_staging_host_only_when_explicitly_set(self):
        req = RequestFactory().get("/", HTTP_HOST="aastha-editorial-cms-staging.onrender.com")
        ctx = site_collections(req)
        self.assertTrue(ctx["studio_v4_premium"])

        with override_settings(STUDIO_V4_PREMIUM_MOTION=False):
            ctx_off = site_collections(req)
            self.assertFalse(ctx_off["studio_v4_premium"])

    @override_settings(
        STUDIO_V4_RELEASE=True,
        STUDIO_V4_CONTEXTUAL_PHOTOS=True,
        STUDIO_V4_CINEMATIC_REVIEW=False,
        ALLOWED_HOSTS=["aastha-editorial-cms-staging.onrender.com", "testserver"],
    )
    def test_hosted_contextual_photos_use_static_urls_and_respect_gate(self):
        req = RequestFactory().get("/", HTTP_HOST="aastha-editorial-cms-staging.onrender.com")
        self.assertTrue(contextual_photos_enabled(req))
        photo = contextual_photo("acne-cheek-macro")
        self.assertIsNotNone(photo)
        self.assertIn("images/studio-v4-contextual/acne-cheek-macro-640.webp", photo["src"])
        self.assertNotIn("/__contextual-photo/", photo["src"])

        # Asset hold middleware blocks direct contextual static URLs when flag is OFF
        with override_settings(STUDIO_V4_CONTEXTUAL_PHOTOS=False):
            self.assertFalse(contextual_photos_enabled(req))
            mw = StudioV4ClinicalAssetHoldMiddleware(lambda r: self.fail("should be blocked"))
            blocked = mw(RequestFactory().get("/assets/images/studio-v4-contextual/acne-cheek-macro-640.webp"))
            self.assertEqual(blocked.status_code, 404)

    @override_settings(
        STAGING_BASIC_AUTH_USER="aastha-stage",
        STAGING_BASIC_AUTH_PASSWORD="stage-review-secret",
    )
    def test_optional_staging_basic_auth_protects_pages_and_leaves_healthz_open(self):
        from django.http import HttpResponse

        mw = StagingAccessRestrictionMiddleware(lambda r: HttpResponse("ok"))

        # Unauthenticated request -> 401 + noindex
        unauth = mw(RequestFactory().get("/"))
        self.assertEqual(unauth.status_code, 401)
        self.assertIn("Basic", unauth["WWW-Authenticate"])
        self.assertEqual(unauth["X-Robots-Tag"], "noindex, nofollow")

        # Render healthz stays open (200)
        health = mw(RequestFactory().get("/healthz/"))
        self.assertEqual(health.status_code, 200)

        # Valid Basic Auth -> 200
        tok = base64.b64encode(b"aastha-stage:stage-review-secret").decode("ascii")
        authed = mw(RequestFactory().get("/", HTTP_AUTHORIZATION=f"Basic {tok}"))
        self.assertEqual(authed.status_code, 200)

        # Wrong credentials -> 401
        bad_tok = base64.b64encode(b"aastha-stage:wrong").decode("ascii")
        denied = mw(RequestFactory().get("/", HTTP_AUTHORIZATION=f"Basic {bad_tok}"))
        self.assertEqual(denied.status_code, 401)

        # Disabled by default when credentials are blank -> 200 pass-through
        with override_settings(STAGING_BASIC_AUTH_USER="", STAGING_BASIC_AUTH_PASSWORD=""):
            open_resp = mw(RequestFactory().get("/"))
            self.assertEqual(open_resp.status_code, 200)
