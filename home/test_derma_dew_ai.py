"""Phase 6.5 unit & security tests for Derma Dew server-side free cloud AI gateway."""

import json
import os
from unittest import mock

from django.test import TestCase, override_settings

from home.studio_v4_dew_ai import (
    BUDGET_GUARD,
    BudgetAndRateGuard,
    CloudflareWorkersAIProvider,
    OpenRouterFreeProvider,
    _validate_action,
    inspect_privacy_and_clinical_safety,
)


class DermaDewCloudAIGatewayTests(TestCase):
    def test_endpoints_404_when_derma_dew_gate_off(self):
        with override_settings(STUDIO_V4_DERMA_DEW=False):
            self.assertEqual(self.client.get("/__derma-dew/health/").status_code, 404)
            self.assertEqual(
                self.client.post(
                    "/__derma-dew/chat/",
                    data=json.dumps({"query": "Hello"}),
                    content_type="application/json",
                ).status_code,
                404,
            )

    def test_pii_and_clinical_firewall_blocks_external_transmission(self):
        for sample in (
            "My phone number is 9876543210 call me",
            "Email me at patient@example.com",
            "Aadhaar 1234 5678 9012",
            "My name is Rahul Sharma",
        ):
            res = inspect_privacy_and_clinical_safety(sample)
            self.assertFalse(res["allow_external"], f"Expected PII blocked for: {sample}")
            self.assertEqual(res["reason"], "pii_detected")
            self.assertTrue(bool(res["notice"]))

        # Acute injury MUST NOT falsely claim PII was shared!
        injury = inspect_privacy_and_clinical_safety("I am hurt in my leg what to do")
        self.assertFalse(injury["allow_external"])
        self.assertEqual(injury["reason"], "urgent_or_out_of_scope_local")
        self.assertEqual(injury["notice"], "")

        for clinical in (
            "Can you diagnose my rash?",
            "Which steroid cream should I apply for my pimples?",
            "कृपया कोई दवाई बताओ",
        ):
            res = inspect_privacy_and_clinical_safety(clinical)
            self.assertFalse(res["allow_external"], f"Expected clinical blocked for: {clinical}")
            self.assertEqual(res["reason"], "clinical_guardrail_local_only")
            self.assertEqual(res["notice"], "")

        for safe in (
            "Hello, how are you?",
            "Are you a Muslim?",
            "Merry Christmas ho ho ho.",
            "What is the capital of India?",
            "I am worried about this spot on my back",
            "I am nervous about going to a doctor",
            "Happy Diwali!",
            "Tell me a short joke",
            "What are Paloura clinic timings?",
            "Where can I read about acne scars?",
        ):
            res = inspect_privacy_and_clinical_safety(safe)
            self.assertTrue(res["allow_external"], f"Expected allowed for: {safe}")

    def test_budget_and_rate_guard_enforces_inr_0_caps(self):
        guard = BudgetAndRateGuard()
        with mock.patch.dict(os.environ, {"DEW_DAILY_REQUEST_LIMIT": "2", "DEW_DAILY_NEURON_LIMIT": "100"}):
            ok, _ = guard.check_allowed("s1")
            self.assertTrue(ok)
            guard.record_usage("s1", "cloudflare-workers-ai", 200, 100, 45.0)
            ok, _ = guard.check_allowed("s1")
            self.assertTrue(ok)
            guard.record_usage("s1", "cloudflare-workers-ai", 200, 100, 60.0)
            ok, reason = guard.check_allowed("s1")
            self.assertFalse(ok)
            self.assertIn("budget_exhausted", reason)

    def test_free_tier_model_allowlists_refuse_paid_and_deprecated_models(self):
        cf = CloudflareWorkersAIProvider()
        for disallowed in (
            "@cf/paid/unauthorized-huge-model",
            "@cf/meta/llama-3.2-1b-instruct",
            "@cf/meta/llama-3.2-3b-instruct",
            "@cf/meta/llama-3.1-8b-instruct-fp8-fast",
            "@cf/meta/llama-3.1-8b-instruct-fp8",
        ):
            with mock.patch.dict(os.environ, {"DEW_CF_MODEL": disallowed}):
                self.assertEqual(cf.model_id(), "@cf/openai/gpt-oss-20b")

        with mock.patch.dict(os.environ, {"DEW_CF_MODEL": "@cf/google/gemma-4-26b-a4b-it"}):
            self.assertEqual(cf.model_id(), "@cf/google/gemma-4-26b-a4b-it")

        or_p = OpenRouterFreeProvider()
        with mock.patch.dict(
            os.environ,
            {
                "DEW_ENABLE_OPENROUTER": "1",
                "DEW_OPENROUTER_PRIVACY_APPROVED": "0",
                "OPENROUTER_API_KEY": "dummy",
                "DEW_OPENROUTER_MODEL": "openai/gpt-4o",
            },
        ):
            self.assertFalse(or_p.is_configured())
            self.assertTrue(or_p.model_id().endswith(":free"))

    def test_chat_endpoint_falls_back_gracefully_on_quota_exhaustion(self):
        with override_settings(STUDIO_V4_DERMA_DEW=True, STUDIO_V4_RELEASE=True):
            with mock.patch.dict(
                os.environ,
                {
                    "CLOUDFLARE_ACCOUNT_ID": "test-acct-123",
                    "CLOUDFLARE_API_TOKEN": "test-tok-456",
                    "DEW_DAILY_REQUEST_LIMIT": "0",
                },
            ):
                resp = self.client.post(
                    "/__derma-dew/chat/",
                    data=json.dumps({"query": "Hello there!", "lang": "en-IN"}),
                    content_type="application/json",
                )
                self.assertEqual(resp.status_code, 200)
                data = resp.json()
                self.assertTrue(data["fallbackToLocal"])
                self.assertEqual(data["reason"], "daily_request_budget_exhausted")
                self.assertFalse(data["externalTransmitted"])
                self.assertEqual(data["provider"], "deterministic-cms-budget-fallback")

    def test_server_side_action_allowlist_rejects_arbitrary_actions(self):
        valid_urls = {"/", "/locations/paloura/", "/treatments/acne-treatment/"}
        self.assertEqual(
            _validate_action({"type": "navigate", "url": "/locations/paloura/"}, valid_urls),
            {"type": "navigate", "url": "/locations/paloura/"},
        )
        self.assertIsNone(_validate_action({"type": "navigate", "url": "https://evil.example/"}, valid_urls))
        self.assertIsNone(_validate_action({"type": "navigate", "url": "javascript:alert(1)"}, valid_urls))
        self.assertIsNone(_validate_action({"type": "submitAppointment"}, valid_urls))
        self.assertIsNone(_validate_action({"type": "sendWhatsApp", "phone": "7006613362"}, valid_urls))

    def test_health_never_exposes_secret_tokens(self):
        with override_settings(STUDIO_V4_DERMA_DEW=True, STUDIO_V4_RELEASE=True):
            with mock.patch.dict(
                os.environ,
                {"CLOUDFLARE_ACCOUNT_ID": "test-acct-123", "CLOUDFLARE_API_TOKEN": "SUPER_SECRET_TOKEN_XYZ"},
            ):
                resp = self.client.get("/__derma-dew/health/")
                self.assertEqual(resp.status_code, 200)
                body = resp.content.decode("utf-8")
                self.assertNotIn("SUPER_SECRET_TOKEN_XYZ", body)
                self.assertNotIn("test-acct-123", body)
                data = resp.json()
                self.assertEqual(data["activeProvider"], "cloudflare-workers-ai")
                self.assertTrue(data["hostedConfigured"])
                self.assertEqual(data["budget"]["expenditurePolicy"], "INR_0_FREE_TIER_ONLY")

    def test_derma_dew_index_reflects_live_wagtail_fee_and_schedule(self):
        from decimal import Decimal
        from wagtail.models import Site
        from home.models import SiteSettings

        with override_settings(STUDIO_V4_DERMA_DEW=True, STUDIO_V4_RELEASE=True):
            site = Site.objects.first()
            if site:
                s = SiteSettings.for_site(site)
                s.consultation_fee = Decimal("650.00")
                s.follow_up_days = 14
                s.save()
            resp = self.client.get("/__derma-dew/index.json")
            self.assertEqual(resp.status_code, 200)
            data = resp.json()
            self.assertEqual(data["source"], "wagtail-live-cms")
            self.assertEqual(data["policy"]["feeAmount"], 650)
            self.assertEqual(data["policy"]["feeDisplay"], "₹650")
            self.assertEqual(data["policy"]["followUpDays"], 14)
            self.assertTrue(len(data["policy"]["preparationChecklist"]) >= 3)
