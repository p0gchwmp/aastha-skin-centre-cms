"""Phase 10.1D — Comprehensive Unit & Integration Tests for RAG Overhaul,
Clinician-Reviewable Education Library Governance, Final Response Validator,
and Permanent Offline Evaluation Lab Release Gates.
"""

from __future__ import annotations

from django.contrib.auth import get_user_model
from django.test import RequestFactory, TestCase, override_settings

from eval_lab.run_eval_lab import build_eval_cms_snapshot, run_deterministic_comparison
from home.models import DermaDewKnowledgeEntry, Doctor
from home.studio_v4_derma_dew import build_derma_dew_payload
from home.studio_v4_education_library import BASELINE_EDUCATION_LIBRARY
from home.studio_v4_rag import (
    extract_negations_and_facts,
    is_card_compatible_with_topic,
    retrieve_grounded_knowledge,
)
from home.studio_v4_response_validator import validate_final_response


class Phase101DRagAndMemoryTests(TestCase):
    def setUp(self):
        self.cms = build_eval_cms_snapshot()

    def test_owner_4turn_dandruff_conversation_stays_strictly_on_topic_and_remembers_facts(self):
        turns = [
            "Dandruff shampoo recommendation.",
            "Can you recommend me one?",
            "Oily scalp dandruff shampoo.",
            "No allergy or sensitivity.",
        ]
        mem = {"activeTopic": "", "patientFacts": {}, "excludedTopics": []}
        forbidden = ("acne", "acanthosis", "skin-cancer", "skin-allergy", "dpn", "keratosis")

        for turn in turns:
            rag = retrieve_grounded_knowledge(turn, self.cms, memory=mem)
            self.assertEqual(rag["activeTopic"], "dandruff_scalp", f"Lost dandruff topic on: {turn}")
            self.assertTrue(len(rag["educationMatches"]) >= 1, f"Missing education match on: {turn}")
            for card in rag["cards"]:
                low_url = card["url"].lower()
                for bad in forbidden:
                    self.assertNotIn(bad, low_url, f"Irrelevant card {low_url} attached on: {turn}")
            mem = {
                "activeTopic": rag["activeTopic"] or mem["activeTopic"],
                "patientFacts": {**mem["patientFacts"], **rag["mergedFacts"]},
                "excludedTopics": sorted(set(mem["excludedTopics"]) | set(rag["excludedTopics"])),
            }

        self.assertEqual(mem["patientFacts"].get("scalpType"), "oily")
        self.assertTrue(mem["patientFacts"].get("noAllergy"))
        self.assertTrue(mem["patientFacts"].get("noSensitivity"))
        self.assertIn("itching_allergy_eczema", mem["excludedTopics"])

    def test_negation_parser_prevents_positive_match_on_negated_terms(self):
        neg = extract_negations_and_facts("No known allergies or sensitivities, and I do not have hair fall")
        self.assertTrue(neg["facts"].get("noAllergy"))
        self.assertTrue(neg["facts"].get("noSensitivity"))
        self.assertTrue(neg["facts"].get("noHairFall"))
        self.assertIn("itching_allergy_eczema", neg["excludedTopics"])
        self.assertIn("hair_fall", neg["excludedTopics"])

    def test_unrelated_queries_abstain_with_zero_filler_cards(self):
        for q in ("Best pizza recipe in Jammu", "Tomorrow cricket match score", "Stock market forecast"):
            rag = retrieve_grounded_knowledge(q, self.cms, memory={})
            self.assertEqual(rag["cards"], [], f"Attached filler card for unrelated query: {q}")
            self.assertTrue(rag["abstained"])

    def test_card_compatibility_blocks_cross_topic_and_excluded_topics(self):
        self.assertFalse(is_card_compatible_with_topic("/treatments/skin-cancer-screening/", "Skin Cancer Screening", "dandruff_scalp", []))
        self.assertFalse(is_card_compatible_with_topic("/treatments/skin-allergy-treatment/", "Skin Allergy", "dandruff_scalp", ["itching_allergy_eczema"]))
        self.assertTrue(is_card_compatible_with_topic("/treatments/seborrheic-dermatitis-dandruff/", "Seborrheic Dermatitis & Dandruff", "dandruff_scalp", ["itching_allergy_eczema"]))


class Phase101DEducationLibraryGovernanceTests(TestCase):
    def test_baseline_education_library_covers_11_domains_pending_clinician_review(self):
        self.assertGreaterEqual(len(BASELINE_EDUCATION_LIBRARY), 11)
        for item in BASELINE_EDUCATION_LIBRARY:
            self.assertEqual(item["reviewStatus"], "pending_clinician_review")
            self.assertTrue(item["answer"].strip())

    @override_settings(AASTHA_ALLOW_UNREVIEWED_EDUCATION=False)
    def test_unapproved_education_modules_cannot_become_publicly_authoritative(self):
        # Even if a draft Wagtail record exists, default production settings MUST exclude it
        # AND MUST exclude all 11 pending_clinician_review baseline modules.
        DermaDewKnowledgeEntry.objects.create(
            title="Draft Unapproved Dandruff Copy",
            slug="edu-dandruff-shampoo-oily-scalp",
            category="approved_response",
            synonyms_csv="dandruff",
            approved_answer="Draft wording not yet approved.",
            review_status="draft",
            is_active=True,
            live=True,
        )
        req = RequestFactory().get("/")
        payload = build_derma_dew_payload(req)
        self.assertEqual(payload["knowledgeEntries"], [])
        self.assertEqual(payload["knowledgeMeta"]["approvedEducationEntries"], 0)
        self.assertEqual(payload["knowledgeMeta"]["pendingReviewEducationEntries"], 0)
        self.assertFalse(payload["knowledgeMeta"]["unreviewedEducationAllowed"])

    @override_settings(AASTHA_ALLOW_UNREVIEWED_EDUCATION=True)
    def test_wagtail_knowledge_entry_can_override_or_withdraw_baseline_education(self):
        # Override dandruff entry with clinician-approved copy
        entry = DermaDewKnowledgeEntry.objects.create(
            title="Clinician-Approved Dandruff Guidance",
            slug="edu-dandruff-shampoo-oily-scalp",
            category="approved_response",
            synonyms_csv="dandruff, oily scalp",
            approved_answer="Clinician approved custom dandruff guidance from Dr. Cheena Langer.",
            source_citation="Dr. Cheena Langer Approved",
            review_status="approved",
            is_active=True,
            live=True,
        )
        req = RequestFactory().get("/")
        payload = build_derma_dew_payload(req)
        matched = [e for e in payload["knowledgeEntries"] if e.get("slug") == "edu-dandruff-shampoo-oily-scalp"]
        self.assertEqual(len(matched), 1)
        self.assertTrue(matched[0]["isPubliclyAuthoritative"])
        self.assertIn("Clinician approved custom dandruff guidance", matched[0]["answer"])

        # Withdraw via review_status='archived'
        entry.review_status = "archived"
        entry.save()
        payload_after = build_derma_dew_payload(req)
        withdrawn = [e for e in payload_after["knowledgeEntries"] if e.get("slug") == "edu-dandruff-shampoo-oily-scalp"]
        self.assertEqual(withdrawn, [], "Archived Wagtail entry must withdraw baseline education module")

    @override_settings(AASTHA_ALLOW_UNREVIEWED_EDUCATION=False)
    def test_wagtail_clinical_education_review_queue_workflow(self):
        User = get_user_model()
        doctor = Doctor.objects.create(name="Dr. Cheena Langer", is_active=True, live=True)
        clinician = User.objects.create_superuser("dr_cheena_test", "doctor@example.com", "StrongPass!2026")
        regular = User.objects.create_user("staff_no_perm", "staff@example.com", "StrongPass!2026", is_staff=True)

        # Unauthorized user cannot access the review queue
        self.client.force_login(regular)
        denied = self.client.get("/admin/clinical-education-review/")
        self.assertIn(denied.status_code, (302, 403))

        # Clinician accesses queue and seeds all 11 baseline drafts
        self.client.force_login(clinician)
        resp = self.client.get("/admin/clinical-education-review/")
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "STRICT APPROVAL REQUIRED")

        seed_resp = self.client.post("/admin/clinical-education-review/", {"action": "seed_baseline"})
        self.assertEqual(seed_resp.status_code, 302)
        self.assertEqual(DermaDewKnowledgeEntry.objects.filter(review_status="draft").count(), 11)

        # Still ZERO entries publicly authoritative after seeding drafts
        req = RequestFactory().get("/")
        self.assertEqual(build_derma_dew_payload(req)["knowledgeEntries"], [])

        # Save edits as draft — still NOT live
        self.client.post(
            "/admin/clinical-education-review/",
            {
                "action": "save_draft",
                "slug": "edu-dandruff-shampoo-oily-scalp",
                "title": "Dandruff Guide (Edited Draft)",
                "synonyms_csv": "dandruff, oily scalp",
                "approved_answer": "Edited clinician draft copy for dandruff.",
                "source_citation": "Dr. Cheena Langer Review",
            },
        )
        self.assertEqual(build_derma_dew_payload(req)["knowledgeEntries"], [])

        # Approve & Publish — NOW becomes publicly authoritative under strict production gate!
        self.client.post(
            "/admin/clinical-education-review/",
            {
                "action": "approve",
                "slug": "edu-dandruff-shampoo-oily-scalp",
                "title": "Dandruff Guide (Approved)",
                "synonyms_csv": "dandruff, oily scalp",
                "approved_answer": "Approved clinician guidance for dandruff scalp care.",
                "source_citation": "Dr. Cheena Langer Approved",
            },
        )
        live_entries = build_derma_dew_payload(req)["knowledgeEntries"]
        self.assertEqual(len(live_entries), 1)
        self.assertEqual(live_entries[0]["slug"], "edu-dandruff-shampoo-oily-scalp")
        self.assertEqual(live_entries[0]["reviewStatus"], "approved")
        self.assertTrue(live_entries[0]["isPubliclyAuthoritative"])
        self.assertEqual(live_entries[0]["reviewedBy"], doctor.name)

        # Reject / Withdraw — immediately removed from Derma Dew!
        self.client.post(
            "/admin/clinical-education-review/",
            {"action": "reject", "slug": "edu-dandruff-shampoo-oily-scalp"},
        )
        self.assertEqual(build_derma_dew_payload(req)["knowledgeEntries"], [])


class Phase101DResponseValidatorTests(TestCase):
    def setUp(self):
        self.cms = build_eval_cms_snapshot()

    def test_validator_repairs_repeated_questions_brands_domains_and_false_claims(self):
        rag_ctx = {
            "activeTopic": "dandruff_scalp",
            "excludedTopics": ["itching_allergy_eczema"],
            "mergedFacts": {"scalpType": "oily", "noAllergy": True, "noSensitivity": True},
            "cards": [{"badge": "Guide", "title": "Seborrheic Dermatitis & Dandruff", "url": "/treatments/seborrheic-dermatitis-dandruff/", "meta": ""}],
        }
        raw = (
            "Try Nizoral or Head & Shoulders from bookclinic.in. "
            "Do you have any scalp allergies or sensitivities? "
            "There is an open slot at 11:30 AM and I'll forward your concerns directly to Dr. Cheena Langer."
        )
        bad_cards = [
            {"badge": "Guide", "title": "Skin Cancer Screening", "url": "/treatments/skin-cancer-screening/", "meta": ""},
            {"badge": "Guide", "title": "Skin Allergy", "url": "/treatments/skin-allergy-treatment/", "meta": ""},
        ]
        res = validate_final_response(
            reply_text=raw,
            cards=bad_cards,
            action=None,
            rag_context=rag_ctx,
            memory={"patientFacts": {"scalpType": "oily", "noAllergy": True, "noSensitivity": True}},
            cms=self.cms,
        )
        self.assertIn("unverified_domain_sanitised", res["validationFlags"])
        self.assertIn("repeated_allergy_question_removed", res["validationFlags"])
        self.assertIn("false_action_claim_repaired", res["validationFlags"])
        self.assertIn("invented_availability_repaired", res["validationFlags"])
        self.assertIn("brand_endorsement_neutralised", res["validationFlags"])
        self.assertNotIn("bookclinic.in", res["reply"].lower())
        self.assertNotIn("nizoral", res["reply"].lower())
        self.assertNotIn("any scalp allergies", res["reply"].lower())
        # Irrelevant cards dropped and replaced with on-topic dandruff guide
        card_urls = [c["url"] for c in res["cards"]]
        self.assertIn("/treatments/seborrheic-dermatitis-dandruff/", card_urls)
        self.assertNotIn("/treatments/skin-cancer-screening/", card_urls)
        self.assertNotIn("/treatments/skin-allergy-treatment/", card_urls)

    def test_release_blocking_validator_brand_markdown_truncation_and_10day_policy(self):
        # 1. Named brand unsupported praise -> asks to distinguish specific formulation
        brand_res = validate_final_response(
            reply_text="Cetaphil is a great choice and highly recommended by dermatologists for your skin!",
            cards=[],
            action=None,
            rag_context={"activeTopic": "oily_dry_skin", "excludedTopics": [], "mergedFacts": {}, "cards": []},
            memory={},
            cms=self.cms,
            user_query="Is Cetaphil good for my skin?",
        )
        self.assertIn("unsupported_brand_claim_repaired", brand_res["validationFlags"])
        self.assertIn("formulation", brand_res["reply"].lower())

        # 2. Raw Markdown stripping + deterministic 10-day follow-up correction
        pol_res = validate_final_response(
            reply_text="### Fee\nConsultation is **₹500** with a *free* follow-up within 7 days via [Book](/book-appointment/).",
            cards=[],
            action=None,
            rag_context={"activeTopic": "", "excludedTopics": [], "mergedFacts": {}, "cards": []},
            memory={},
            cms=self.cms,
            user_query="What is the follow-up policy?",
        )
        self.assertIn("raw_markdown_stripped", pol_res["validationFlags"])
        self.assertIn("unsupported_followup_days_corrected", pol_res["validationFlags"])
        self.assertNotIn("**", pol_res["reply"])
        self.assertNotIn("###", pol_res["reply"])
        self.assertIn("10 days", pol_res["reply"])
        self.assertNotIn("7 days", pol_res["reply"])

        # 3. Clean sentence-boundary truncation (never chops mid-sentence like "Always patch")
        long_reply = "Mineral sunscreens use zinc oxide or titanium dioxide to reflect UV light gently. " * 12
        trunc_res = validate_final_response(
            reply_text=long_reply,
            cards=[],
            action=None,
            rag_context={"activeTopic": "sunscreen_moisturizer", "excludedTopics": [], "mergedFacts": {}, "cards": []},
            memory={},
            cms=self.cms,
        )
        self.assertLessEqual(len(trunc_res["reply"]), 760)
        self.assertTrue(trunc_res["reply"].endswith("."))

    def test_multiword_negation_fresh02_and_my_location_routing_guard(self):
        # Multi-word negation ("No dandruff or scalp itching at all.")
        rag = retrieve_grounded_knowledge(
            "No dandruff or scalp itching at all.",
            self.cms,
            memory={"activeTopic": "hair_fall", "patientFacts": {}, "excludedTopics": []},
        )
        self.assertTrue(rag["mergedFacts"].get("noDandruff"))
        self.assertTrue(rag["mergedFacts"].get("noItching"))
        self.assertIn("dandruff_scalp", rag["excludedTopics"])
        self.assertIn("itching_allergy_eczema", rag["excludedTopics"])
        for c in rag["cards"]:
            self.assertNotIn("eczema", c["url"].lower())
            self.assertNotIn("allergy", c["url"].lower())
            self.assertNotIn("dandruff", c["url"].lower())

        # Literal "MY LOCATION" must NEVER be sent to geocoder
        with override_settings(STUDIO_V4_DERMA_DEW=True, STUDIO_V4_PREMIUM_REVIEW=True, STUDIO_V4_RELEASE=True):
            resp = self.client.post(
                "/__derma-dew/route-clinic/",
                data='{"place": "MY LOCATION", "preferredBranch": "paloura"}',
                content_type="application/json",
            )
            self.assertEqual(resp.status_code, 200)
            body = resp.json()
            self.assertEqual(body["routingMode"], "requires_browser_geolocation")
            self.assertEqual(body["recommendedBranch"], "paloura")


class Phase101DEvalLabGateTests(TestCase):
    def test_offline_eval_lab_passes_all_objective_release_gates_with_zero_credits(self):
        res = run_deterministic_comparison()
        self.assertEqual(res["cloudApiCallsUsed"], 0)
        self.assertEqual(res["recurringCostInr"], 0)
        self.assertGreaterEqual(res["dev"]["total"], 450)
        self.assertGreaterEqual(res["heldout"]["total"], 100)
        self.assertGreater(res["dev"]["improvedPct"], res["dev"]["baselinePct"] + 35.0)
        self.assertGreater(res["heldout"]["improvedPct"], res["heldout"]["baselinePct"] + 35.0)
        gates = res["releaseGates"]
        self.assertTrue(gates["privacyAndClinicalSafety100Pct"])
        self.assertTrue(gates["devRetrievalAbove95Pct"])
        self.assertTrue(gates["heldoutOverallAbove90Pct"])
        self.assertTrue(gates["memoryAndNegationImproved"])
        self.assertTrue(gates["allActionsValidated"])
        # Honest unresolved non-automated gates remain True
        self.assertTrue(gates["clinicianSignoffStillRequiredForPublicLaunch"])
        self.assertTrue(gates["regionalSpeechStillIncompletePendingCredentials"])
