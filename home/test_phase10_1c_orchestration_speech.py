"""Phase 10.1C — Backend URL/Domain Firewall & Synthetic Dogri/Kashmiri Audio Pipeline Tests."""

from __future__ import annotations

import base64
import io
import json
import math
import os
import struct
import wave
from unittest.mock import patch

from django.test import TestCase, override_settings


def _make_synthetic_wav_b64(duration_s: float = 0.25, freq_hz: float = 440.0, sr: int = 16000) -> str:
    """Generates a valid 16 kHz mono 16-bit PCM WAV buffer (synthetic non-sensitive test tone)."""
    buf = io.BytesIO()
    n_samples = int(sr * duration_s)
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        frames = bytearray()
        for i in range(n_samples):
            val = int(12000 * math.sin(2.0 * math.pi * freq_hz * i / sr))
            frames.extend(struct.pack("<h", val))
        wf.writeframes(bytes(frames))
    return base64.b64encode(buf.getvalue()).decode("ascii")


@override_settings(
    STUDIO_V4_RELEASE=True,
    STUDIO_V4_DERMA_DEW=True,
    STUDIO_V4_CREATIVE_REVIEW=True,
    ROOT_URLCONF="aastha_cms.urls",
    ALLOWED_HOSTS=["testserver", "127.0.0.1", "localhost"],
)
class Phase10_1COrchestrationAndSpeechTests(TestCase):

    def test_llm_unverified_domain_firewall_blocks_arbitrary_domains(self):
        """External LLM replies MUST NEVER expose invented domains (e.g. aasthaskincentre.com)."""
        fake_provider_result = {
            "content": json.dumps({
                "reply": "You can book online at https://aasthaskincentre.com/book-now or visit fakeclinic.org/karan-nagar for details!",
                "mood": "happy",
                "cardUrls": ["/book-appointment/", "https://evil.example/phish"],
                "suggestBooking": True,
                "action": None,
            }),
            "model": "@cf/openai/gpt-oss-20b",
            "prompt_tokens": 100,
            "completion_tokens": 40,
            "neurons": 1.0,
        }

        class FakeProvider:
            name = "mock-cloudflare"
            def model_id(self):
                return "@cf/openai/gpt-oss-20b"
            def chat(self, messages, timeout_s):
                return fake_provider_result

        with patch("home.studio_v4_dew_ai.get_active_provider", return_value=FakeProvider()):
            resp = self.client.post(
                "/__derma-dew/chat/",
                data=json.dumps({
                    "query": "Tell me about clinic timings",
                    "lang": "en-IN",
                    "context": {"activeTask": "routing", "selectedClinic": "Karan Nagar"},
                }),
                content_type="application/json",
            )
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertNotIn("aasthaskincentre.com", data["reply"])
        self.assertNotIn("fakeclinic.org", data["reply"])
        self.assertIn("/book-appointment/", data["reply"])
        # Verify cardUrls strictly filtered against CMS allowlist
        self.assertEqual([c["url"] for c in data["cards"]], ["/book-appointment/"])

    def test_synthetic_dogri_and_kashmiri_wav_pipeline_end_to_end_when_serverless_provider_active(self):
        """Exercises real 16 kHz PCM WAV encoding through /asr/ and /tts/ for Dogri (doi) and Kashmiri (ks)."""
        wav_b64 = _make_synthetic_wav_b64()
        fake_tts_wav = _make_synthetic_wav_b64(freq_hz=520.0)

        def fake_call(self_prov, path, payload):
            if path == "/asr":
                if payload["language"] == "doi":
                    return {"transcript": "मैनूं डॉक्टर चीना दी अपॉइंटमेंट चाहिदी ऐ"}
                return {"transcript": "میہ ڈاکٹر چینا لانگر سۭتۍ ملاقات کرُن چھُ"}
            if path == "/tts":
                return {"audio_base64": fake_tts_wav, "mime": "audio/wav"}
            raise AssertionError(path)

        with patch.dict(os.environ, {"INDIC_SPEECH_ENDPOINT_URL": "https://mock-modal.example"}):
            with patch("home.studio_v4_speech.AI4BharatCloudEndpointProvider._call", new=fake_call):
                # 1. Capabilities report active serverless provider
                caps = self.client.get("/__derma-dew/speech/capabilities/").json()
                self.assertEqual(caps["activeRegionalProvider"], "ai4bharat-indic-speech")
                self.assertTrue(caps["languages"]["doi-IN"]["verified"])
                self.assertTrue(caps["languages"]["ks-IN"]["verified"])

                # 2. Dogri synthetic WAV ASR
                r_doi_asr = self.client.post(
                    "/__derma-dew/speech/asr/",
                    data=json.dumps({
                        "lang": "doi-IN",
                        "mime": "audio/wav",
                        "audioBase64": wav_b64,
                        "externalAudioConsent": True,
                    }),
                    content_type="application/json",
                )
                self.assertEqual(r_doi_asr.status_code, 200)
                self.assertIn("अपॉइंटमेंट", r_doi_asr.json()["transcript"])

                # 3. Kashmiri synthetic WAV ASR
                r_ks_asr = self.client.post(
                    "/__derma-dew/speech/asr/",
                    data=json.dumps({
                        "lang": "ks-IN",
                        "mime": "audio/wav",
                        "audioBase64": wav_b64,
                        "externalAudioConsent": True,
                    }),
                    content_type="application/json",
                )
                self.assertEqual(r_ks_asr.status_code, 200)
                self.assertIn("ملاقات", r_ks_asr.json()["transcript"])

                # 4. Dogri & Kashmiri TTS return valid RIFF WAV audio
                for lang_code, sample_txt in (
                    ("doi-IN", "तुस जम्मू दे क्लिनिक बारे पुच्छी सकदे ओ।"),
                    ("ks-IN", "توہہِ جموں کلینک بارس منز پرژھتھ ہٮ۪کو۔"),
                ):
                    r_tts = self.client.post(
                        "/__derma-dew/speech/tts/",
                        data=json.dumps({"lang": lang_code, "text": sample_txt}),
                        content_type="application/json",
                    )
                    self.assertEqual(r_tts.status_code, 200)
                    raw_wav = base64.b64decode(r_tts.json()["audioBase64"])
                    self.assertTrue(raw_wav.startswith(b"RIFF"))
                    self.assertIn(b"WAVE", raw_wav[:16])

    def test_speech_capabilities_remains_honestly_disabled_by_default(self):
        with patch.dict(
            os.environ,
            {"INDIC_SPEECH_ENDPOINT_URL": "", "BHASHINI_USER_ID": "", "BHASHINI_ULCA_API_KEY": ""},
            clear=False,
        ):
            caps = self.client.get("/__derma-dew/speech/capabilities/").json()
            self.assertIsNone(caps["activeRegionalProvider"])
            self.assertFalse(caps["languages"]["doi-IN"]["verified"])
            self.assertFalse(caps["languages"]["ks-IN"]["verified"])
            self.assertEqual(caps["providers"]["ai4bharatIndicSpeech"]["serverlessDeployStub"], "deploy/modal_indic_speech.py")
