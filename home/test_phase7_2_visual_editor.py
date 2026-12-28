"""Phase 7.2 tests: Visual Website Editor guardrails, preview studio & admin-only access."""

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase

from home.blocks import HeroBlock, LayoutBlock, LinkBlock


class Phase72VisualEditorTests(TestCase):
    def test_visual_editor_studio_requires_admin_authentication(self):
        # Unauthenticated visitor MUST be redirected to admin login
        resp = self.client.get("/admin/visual-editor/")
        self.assertIn(resp.status_code, {302, 403})

        # Authorised admin gets full studio with responsive preview controls
        User = get_user_model()
        admin = User.objects.create_superuser("editor_test", "editor@example.invalid", "StrongPass!123")
        self.client.force_login(admin)
        auth_resp = self.client.get("/admin/visual-editor/")
        self.assertEqual(auth_resp.status_code, 200)
        self.assertContains(auth_resp, "Desktop (1440px)")
        self.assertContains(auth_resp, "Tablet (768px)")
        self.assertContains(auth_resp, "Mobile (390px)")

    def test_hero_heading_and_background_media_validation(self):
        block = HeroBlock()
        too_long = "A" * 145
        with self.assertRaises(ValidationError):
            block.clean({
                "heading": too_long,
                "media_position": "none",
                "buttons": [],
                "layout": {"placement": "flow", "width": "content", "theme": "default", "text_alignment": "left", "top_spacing": "lg", "bottom_spacing": "lg"},
            })

        with self.assertRaises(ValidationError):
            block.clean({
                "heading": "Valid short heading",
                "media_position": "background",
                "image": None,
                "video_url": "",
                "buttons": [],
                "layout": {"placement": "flow", "width": "content", "theme": "default", "text_alignment": "left", "top_spacing": "lg", "bottom_spacing": "lg"},
            })

    def test_link_block_rejects_unsafe_url_schemes(self):
        block = LinkBlock()
        with self.assertRaises(ValidationError):
            block.clean({
                "label": "Unsafe link",
                "global_action": "",
                "page": None,
                "external_url": "javascript:alert(1)",
                "new_tab": False,
            })

    def test_layout_block_supports_visibility_toggles(self):
        block = LayoutBlock()
        cleaned = block.clean({
            "placement": "flow",
            "width": "content",
            "theme": "default",
            "text_alignment": "left",
            "top_spacing": "lg",
            "bottom_spacing": "lg",
            "hide_on_mobile": True,
            "hide_on_desktop": False,
            "is_hidden": True,
        })
        self.assertTrue(cleaned["is_hidden"])
        self.assertTrue(cleaned["hide_on_mobile"])
