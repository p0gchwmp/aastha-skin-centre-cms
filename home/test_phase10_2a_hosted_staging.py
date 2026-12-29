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

    def test_deterministic_content_hash_incremental_build_and_stale_pruning(self):
        import os
        import tempfile
        from PIL import Image
        from tools.build_visual_cue_assets import build_assets

        with tempfile.TemporaryDirectory(prefix="aastha-hash-cache-") as tmp:
            root = Path(tmp)
            src_dir = root / "src"
            out_dir = root / "out"
            manifest = root / "build-manifest.json"
            src_dir.mkdir()

            # Create a 1024x1024 test source image (white canvas + distinct center subject)
            from PIL import ImageDraw

            img_path = src_dir / "sample.png"
            base_img = Image.new("RGBA", (1024, 1024), (255, 255, 255, 255))
            ImageDraw.Draw(base_img).rectangle((256, 256, 768, 768), fill=(20, 80, 60, 255))
            base_img.save(img_path)
            sources = {"sample-cue": "sample.png"}
            cfg = {"sizes": [64, 128], "format": "WEBP", "quality": 80, "method": 4}

            # 1. Clean build generates both outputs and writes manifest
            changed_clean = build_assets(
                source_dir=src_dir,
                output_dir=out_dir,
                manifest_path=manifest,
                approved_sources=sources,
                encode_config=cfg,
            )
            self.assertEqual(len(changed_clean), 2)
            self.assertTrue(manifest.is_file())

            # 2. Incremental build reuses outputs EVEN IF mtime is altered (not mtime-based!)
            os.utime(img_path, (2_000_000_000, 2_000_000_000))
            changed_inc = build_assets(
                source_dir=src_dir,
                output_dir=out_dir,
                manifest_path=manifest,
                approved_sources=sources,
                encode_config=cfg,
            )
            self.assertEqual(changed_inc, [], "Unchanged content must be reused even when mtime changes")

            # 3. Stale/orphan asset in output_dir is pruned automatically
            stale_file = out_dir / "obsolete-old-64.webp"
            stale_file.write_bytes(b"stale")
            changed_prune = build_assets(
                source_dir=src_dir,
                output_dir=out_dir,
                manifest_path=manifest,
                approved_sources=sources,
                encode_config=cfg,
            )
            self.assertFalse(stale_file.exists())
            self.assertIn(stale_file, changed_prune)

            # 4. Dependency version change triggers regeneration
            changed_dep = build_assets(
                source_dir=src_dir,
                output_dir=out_dir,
                manifest_path=manifest,
                approved_sources=sources,
                encode_config=cfg,
                dependencies={"pillow": "99.9.9", "webp": "9.9.9"},
            )
            # Even if bytes match, manifest updated to new dependency signature
            m_data = json.loads(manifest.read_text(encoding="utf-8"))
            self.assertEqual(m_data["dependencies"]["pillow"], "99.9.9")

            # 5. Source image byte change triggers regeneration
            mod_img = Image.new("RGBA", (1024, 1024), (255, 255, 255, 255))
            ImageDraw.Draw(mod_img).rectangle((256, 256, 768, 768), fill=(160, 40, 60, 255))
            mod_img.save(img_path)
            changed_src = build_assets(
                source_dir=src_dir,
                output_dir=out_dir,
                manifest_path=manifest,
                approved_sources=sources,
                encode_config=cfg,
            )
            self.assertEqual(len(changed_src), 2)

            # 6. Output corruption/deletion triggers regeneration
            (out_dir / "sample-cue-64.webp").write_bytes(b"corrupted")
            changed_corrupt = build_assets(
                source_dir=src_dir,
                output_dir=out_dir,
                manifest_path=manifest,
                approved_sources=sources,
                encode_config=cfg,
            )
            self.assertIn(out_dir / "sample-cue-64.webp", changed_corrupt)

            # 7. Config change (e.g. removing size 128) regenerates manifest & prunes obsolete size
            cfg_small = {"sizes": [64], "format": "WEBP", "quality": 80, "method": 4}
            changed_cfg = build_assets(
                source_dir=src_dir,
                output_dir=out_dir,
                manifest_path=manifest,
                approved_sources=sources,
                encode_config=cfg_small,
            )
            self.assertFalse((out_dir / "sample-cue-128.webp").exists())
            self.assertIn(out_dir / "sample-cue-128.webp", changed_cfg)
