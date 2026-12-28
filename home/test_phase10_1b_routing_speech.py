"""Phase 10.1B — Live Routing Endpoint, Offline Fallback, Speech Provider Abstraction & Gate Tests."""

from __future__ import annotations

import base64
import json
from unittest.mock import patch

from django.test import TestCase, override_settings

from home.studio_v4_dew_ai import _detect_request_lang
from home.studio_v4_routing import route_to_aastha_clinics


@override_settings(
    STUDIO_V4_RELEASE=True,
    STUDIO_V4_DERMA_DEW=True,
    STUDIO_V4_CREATIVE_REVIEW=True,
    ROOT_URLCONF="aastha_cms.urls",
    ALLOWED_HOSTS=["testserver", "127.0.0.1", "localhost"],
)
class Phase101BRoutingAndSpeechTests(TestCase):
    def test_routing_endpoint_returns_live_distances_when_providers_succeed(self):
        with (
            patch("home.studio_v4_routing.geocode_place_live", return_value={
                "lat": 32.6766, "lon": 74.8843, "displayName": "Narwal, Jammu, J&K, India",
                "provider": "osm-nominatim", "attribution": "© OpenStreetMap contributors",
            }),
            patch("home.studio_v4_routing.compute_road_route_live", side_effect=[
                {"distanceKm": 8.4, "durationMin": 18, "mode": "driving", "provider": "osrm-osm", "attribution": "OSRM / OSM"},
                {"distanceKm": 12.1, "durationMin": 25, "mode": "driving", "provider": "osrm-osm", "attribution": "OSRM / OSM"},
            ]),
        ):
            resp = self.client.post(
                "/__derma-dew/route-clinic/",
                data=json.dumps({"place": "Narwal", "mode": "driving"}),
                content_type="application/json",
            )
            self.assertEqual(resp.status_code, 200)
            body = resp.json()
            self.assertEqual(body["routingMode"], "live_road_routing")
            self.assertEqual(body["recommendedBranch"], "karan-nagar")
            self.assertEqual(body["alternatives"][0]["distanceKm"], 8.4)
            self.assertEqual(body["alternatives"][1]["distanceKm"], 12.1)
            self.assertIn("google.com/maps/dir/", body["alternatives"][0]["directionsUrl"])

    def test_routing_offline_fallback_never_invents_distances(self):
        with patch("home.studio_v4_routing.geocode_place_live", return_value=None):
            resp = self.client.post(
                "/__derma-dew/route-clinic/",
                data=json.dumps({"place": "Unknown Remote Hamlet 999"}),
                content_type="application/json",
            )
            self.assertEqual(resp.status_code, 200)
            body = resp.json()
            self.assertEqual(body["routingMode"], "offline_cms_fallback")
            self.assertIn("temporarily unavailable", body["disclosure"].lower())
            for alt in body["alternatives"]:
                self.assertIsNone(alt["distanceKm"])
                self.assertIsNone(alt["durationMin"])

    def test_routing_security_guards_and_production_gate(self):
        # Oversized body -> 413
        big = self.client.post(
            "/__derma-dew/route-clinic/",
            data=json.dumps({"place": "x" * 3000}),
            content_type="application/json",
        )
        self.assertEqual(big.status_code, 413)
        # Invalid coords -> 400
        bad = self.client.post(
            "/__derma-dew/route-clinic/",
            data=json.dumps({"lat": 999, "lon": 999}),
            content_type="application/json",
        )
        self.assertEqual(bad.status_code, 400)
        # Production-safe gate OFF -> 404
        with override_settings(STUDIO_V4_DERMA_DEW=False):
            self.assertEqual(self.client.get("/__derma-dew/speech/capabilities/").status_code, 404)
            self.assertEqual(
                self.client.post("/__derma-dew/route-clinic/", data="{}", content_type="application/json").status_code,
                404,
            )

    def test_regional_speech_capabilities_consent_format_and_disabled_by_default(self):
        cap = self.client.get("/__derma-dew/speech/capabilities/")
        self.assertEqual(cap.status_code, 200)
        data = cap.json()
        self.assertIsNone(data["activeRegionalProvider"])
        self.assertFalse(data["languages"]["doi-IN"]["verified"])
        self.assertFalse(data["languages"]["ks-IN"]["verified"])
        self.assertEqual(data["expenditurePolicy"], "INR_0_NO_PAID_SPEECH_ACTIVATION")

        # Missing consent -> 400
        no_consent = self.client.post(
            "/__derma-dew/speech/asr/",
            data=json.dumps({"lang": "doi-IN", "mime": "audio/wav", "audioBase64": base64.b64encode(b"0" * 128).decode()}),
            content_type="application/json",
        )
        self.assertEqual(no_consent.status_code, 400)
        self.assertEqual(no_consent.json()["error"], "explicit_audio_consent_required")

        # Invalid MIME format -> 400
        bad_mime = self.client.post(
            "/__derma-dew/speech/asr/",
            data=json.dumps({"lang": "doi-IN", "externalAudioConsent": True, "mime": "application/pdf", "audioBase64": base64.b64encode(b"0" * 128).decode()}),
            content_type="application/json",
        )
        self.assertEqual(bad_mime.status_code, 400)
        self.assertEqual(bad_mime.json()["error"], "invalid_audio_format")

        # Valid consent + format while regional provider disabled -> 503 provider_unavailable
        unavail = self.client.post(
            "/__derma-dew/speech/asr/",
            data=json.dumps({"lang": "doi-IN", "externalAudioConsent": True, "mime": "audio/wav", "audioBase64": base64.b64encode(b"0" * 128).decode()}),
            content_type="application/json",
        )
        self.assertEqual(unavail.status_code, 503)
        self.assertEqual(unavail.json()["error"], "regional_speech_provider_unavailable")

    def test_language_detection_respects_sticky_dogri_and_english_festivals(self):
        self.assertEqual(_detect_request_lang("doi-IN", "asi te vadiya"), "doi-IN")
        self.assertEqual(_detect_request_lang("doi-IN", "Hello what's up Merry Christmas"), "en-IN")
        self.assertEqual(_detect_request_lang("en-IN", "dogri vich gal karo"), "doi-IN")
