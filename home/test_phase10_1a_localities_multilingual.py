"""Phase 10.1A — Jammu Locality CMS, Regional Multilingual Glossary, Idempotency & Action Allowlist Tests."""

from __future__ import annotations

import json
from concurrent.futures import ThreadPoolExecutor

from django.test import TestCase, TransactionTestCase, override_settings
from django.utils import timezone

from home.models import AppointmentRequest, JammuLocalityRecommendation, RegionalLanguageTerm
from home.studio_v4_dew_ai import _detect_request_lang, _validate_action


@override_settings(
    STUDIO_V4_RELEASE=True,
    STUDIO_V4_DERMA_DEW=True,
    STUDIO_V4_CREATIVE_REVIEW=True,
    ROOT_URLCONF="aastha_cms.urls",
    ALLOWED_HOSTS=["testserver", "127.0.0.1", "localhost"],
)
class Phase101ALocalityAndMultilingualTests(TestCase):
    def test_rupnagar_maps_to_paloura_and_cms_override_and_draft_isolation(self):
        idx = self.client.get("/__derma-dew/index.json").json()
        locs = {item["slug"]: item for item in idx["localities"]}
        self.assertIn("roop-nagar", locs)
        self.assertEqual(locs["roop-nagar"]["branch"], "paloura")
        self.assertIn("rupnagar", [a.lower() for a in locs["roop-nagar"]["aliases"]])
        self.assertEqual(locs["janipur"]["branch"], "paloura")
        self.assertEqual(locs["bantalab"]["branch"], "paloura")
        self.assertEqual(locs["muthi"]["branch"], "paloura")
        self.assertEqual(locs["gandhi-nagar"]["branch"], "karan-nagar")
        self.assertEqual(locs["trikuta-nagar"]["branch"], "karan-nagar")
        self.assertEqual(locs["out-of-jammu-jk"]["branch"], "both")

        # Unpublished draft locality MUST NOT appear in live index
        draft_loc = JammuLocalityRecommendation(
            name="Draft Secret Colony",
            slug="draft-secret-colony",
            recommended_branch="paloura",
            aliases_csv="secret colony",
            live=False,
        )
        draft_loc.save()
        idx2 = self.client.get("/__derma-dew/index.json").json()
        self.assertFalse(any(l["slug"] == "draft-secret-colony" for l in idx2["localities"]))

        # Published Wagtail locality propagates live immediately
        pub_loc = JammuLocalityRecommendation(
            name="Kunjwani Bypass",
            slug="kunjwani-bypass",
            recommended_branch="karan-nagar",
            aliases_csv="kunjwani, kunjwani chowk",
            guidance_note="Karan Nagar / Amphalla is the closer central Jammu branch.",
            live=True,
        )
        pub_loc.save()
        idx3 = self.client.get("/__derma-dew/index.json").json()
        live_map = {l["slug"]: l for l in idx3["localities"]}
        self.assertIn("kunjwani-bypass", live_map)
        self.assertEqual(live_map["kunjwani-bypass"]["source"], "wagtail_cms")

    def test_regional_terms_live_propagation_and_draft_isolation(self):
        draft_term = RegionalLanguageTerm(
            language="dogri",
            term="Draft Dogri Term",
            aliases_csv="draftdogri",
            canonical_intent="acne",
            english_meaning="Draft test",
            live=False,
        )
        draft_term.save()
        pub_term = RegionalLanguageTerm(
            language="kashmiri",
            term="زِلدک داغ",
            aliases_csv="zildak daag, zild daag",
            canonical_intent="pigmentation",
            english_meaning="Skin pigmentation spots",
            regional_response_hint="زِلدک داغ خاطرٕ ڈاکٹر چینا لانگر نِش معائنہ بہتر چھُ۔",
            live=True,
        )
        pub_term.save()
        idx = self.client.get("/__derma-dew/index.json").json()
        terms = idx["regionalTerms"]
        self.assertFalse(any(t["term"] == "Draft Dogri Term" for t in terms))
        self.assertTrue(any(t["term"] == "زِلدک داغ" and t["source"] == "wagtail_cms" for t in terms))

    def test_multilingual_language_detection(self):
        self.assertEqual(_detect_request_lang("en-IN", "I am coming from Rupnagar"), "en-IN")
        self.assertEqual(_detect_request_lang("en-IN", "नमस्ते, पलौरा क्लिनिक का समय क्या है?"), "hi-IN")
        self.assertEqual(_detect_request_lang("en-IN", "मूँह ते खुरक होआ दी ऐ, कित्थे जाणा?"), "doi-IN")
        self.assertEqual(_detect_request_lang("en-IN", "clinic kithe ae te fees kinni ae?"), "doi-IN")
        self.assertEqual(_detect_request_lang("en-IN", "پلورا کلینک کتہِ چھُ؟"), "ks-IN")
        self.assertEqual(_detect_request_lang("en-IN", "Mye chhu wal tshun, clinic kati chhu?"), "ks-IN")

    def test_server_action_allowlist_blocks_hallucinations_and_unrequested_maps(self):
        valid_urls = {"/treatments/acne-treatment/", "/locations/paloura/", "/dr-cheena-langer/"}
        # Valid allowlisted actions
        self.assertEqual(
            _validate_action({"type": "navigate", "url": "/treatments/acne-treatment/"}, valid_urls, "open acne"),
            {"type": "navigate", "url": "/treatments/acne-treatment/"},
        )
        self.assertEqual(
            _validate_action({"type": "switchLanguage", "lang": "doi-IN"}, valid_urls, "speak dogri"),
            {"type": "switchLanguage", "lang": "doi-IN"},
        )
        self.assertEqual(
            _validate_action({"type": "openSection", "anchor": "guide-preparation"}, valid_urls, "go to preparation"),
            {"type": "openSection", "anchor": "guide-preparation"},
        )
        self.assertEqual(
            _validate_action({"type": "searchSite", "query": "melasma"}, valid_urls, "search melasma"),
            {"type": "searchSite", "query": "melasma"},
        )
        self.assertEqual(
            _validate_action({"type": "openDirections", "branch": "paloura"}, valid_urls, "open google maps directions to paloura"),
            {"type": "openDirections", "branch": "paloura"},
        )
        # Blocked hallucinations / attacks / unintended maps popups
        self.assertIsNone(_validate_action({"type": "openDirections", "branch": "paloura"}, valid_urls, "what is the fee at paloura?"))
        self.assertIsNone(_validate_action({"type": "navigate", "url": "https://evil.example/phish"}, valid_urls, "go"))
        self.assertIsNone(_validate_action({"type": "navigate", "url": "javascript:alert(1)"}, valid_urls, "go"))
        self.assertIsNone(_validate_action({"type": "navigate", "url": "/admin/"}, valid_urls, "open admin"))
        self.assertIsNone(_validate_action({"type": "eval", "code": "alert(1)"}, valid_urls, "run"))
        self.assertIsNone(_validate_action({"type": "openSection", "anchor": "../../etc/passwd"}, valid_urls, "jump"))
        self.assertIsNone(_validate_action({"type": "switchLanguage", "lang": "xx-BAD"}, valid_urls, "lang"))


@override_settings(
    AASTHA_ENABLE_RECEPTION_CAPTURE=True,
    ROOT_URLCONF="aastha_cms.urls",
    ALLOWED_HOSTS=["testserver", "127.0.0.1", "localhost"],
)
class Phase101AIdempotentSubmissionTests(TransactionTestCase):
    def test_idempotency_key_and_duplicate_submissions_never_create_duplicates(self):
        payload = {
            "name": "Idempotent Synthetic",
            "mobile": "9000000123",
            "clinic": "Paloura Chowk",
            "date": timezone.localdate().isoformat(),
            "time": "6:30 PM",
            "concern": "Acne or pimples",
            "source": "derma_dew",
            "whatsappPrepared": True,
            "consent": True,
            "idempotencyKey": "ast-test-idem-key-001",
        }
        r1 = self.client.post(
            "/__appointment-request/submit/",
            data=json.dumps(payload),
            content_type="application/json",
            HTTP_IDEMPOTENCY_KEY="ast-test-idem-key-001",
        )
        self.assertEqual(r1.status_code, 201)
        ref1 = r1.json()["referenceCode"]

        # Replay after browser refresh or repeated voice command with same idempotency key
        r2 = self.client.post(
            "/__appointment-request/submit/",
            data=json.dumps(payload),
            content_type="application/json",
            HTTP_IDEMPOTENCY_KEY="ast-test-idem-key-001",
        )
        self.assertEqual(r2.status_code, 200)
        self.assertTrue(r2.json()["duplicatePrevented"])
        self.assertTrue(r2.json()["idempotentReplay"])
        self.assertEqual(r2.json()["referenceCode"], ref1)

        # Replay WITHOUT idempotency key (different tab / refresh) still deduped by active_dedupe_key
        payload_no_key = {k: v for k, v in payload.items() if k != "idempotencyKey"}
        r3 = self.client.post(
            "/__appointment-request/submit/",
            data=json.dumps(payload_no_key),
            content_type="application/json",
        )
        self.assertEqual(r3.status_code, 200)
        self.assertTrue(r3.json()["duplicatePrevented"])
        self.assertEqual(r3.json()["referenceCode"], ref1)
        self.assertEqual(AppointmentRequest.objects.filter(requester_mobile="9000000123").count(), 1)
