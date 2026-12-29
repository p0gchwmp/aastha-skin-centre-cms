"""Phase 10.1B — Modular Regional Speech Provider Abstraction (ASR & TTS).

Separates Speech Recognition (ASR) and Speech Synthesis (TTS) cleanly across providers:
1. Browser Native Web Speech API (₹0 cost, zero server load):
   - Reliable for `en-IN` and `hi-IN` where browser/OS voices & recognition exist.
   - Standard browsers generally lack native Dogri (`doi-IN`) and Kashmiri (`ks-IN`) ASR/TTS.
2. BHASHINI ULCA Pipeline Adapter (Conformer / Bodhan ASR + IITM / Bodhan Indic TTS):
   - Covers `doi` (Dogri) and `ks` (Kashmiri) as scheduled Indian languages.
   - Strictly DISABLED by default (`BHASHINI_POC_ENABLED=0`) because BHASHINI self-service
     portal access is PoC/non-commercial; production commercial use requires credentials +
     formal Digital India BHASHINI Division commercial/enterprise onboarding.
3. AI4Bharat Open-Weight Self-Hosted Adapter (IndicConformer-600M MIT ASR + Bodhan Indic-Speak TTS):
   - MIT license (IndicConformer-600M, supports all 22 scheduled Indian languages including `doi` & `ks`).
   - Bodhan AI Open Model License (Indic-Speak, `doi` & `ks` in Preview tier).
   - Strictly DISABLED by default until owner provisions an independent cloud inference endpoint
     (`INDIC_SPEECH_ENDPOINT_URL`) — never depends on the owner's PC remaining powered on!

Privacy & Security:
- Strictly gated behind `derma_dew_enabled(request)` (404 on production-safe 9186).
- Explicit `externalAudioConsent: true` required before transmitting any audio externally.
- Zero audio storage (strictly in-memory transient buffer only), max 2 MB upload, MIME/format validation.
"""

from __future__ import annotations

import base64
import json
import os
import urllib.error
import urllib.request
from typing import Any

from django.http import Http404, JsonResponse
from django.views.decorators.csrf import csrf_exempt

from home.studio_v4_derma_dew import derma_dew_enabled

MAX_ASR_BODY_BYTES = 2 * 1024 * 1024  # 2 MB audio cap
MAX_TTS_BODY_BYTES = 4096
ALLOWED_AUDIO_MIMES = {"audio/wav", "audio/x-wav", "audio/webm", "audio/ogg", "audio/mpeg", "audio/mp4"}
LANG_TO_ISO = {"en-IN": "en", "hi-IN": "hi", "doi-IN": "doi", "ks-IN": "ks"}


class BaseSpeechProvider:
    name = "base"

    def is_enabled(self) -> bool:
        return False

    def transcribe(self, audio_b64: str, lang_iso: str, audio_format: str = "wav") -> dict[str, Any]:
        raise NotImplementedError

    def synthesize(self, text: str, lang_iso: str, gender: str = "female") -> dict[str, Any]:
        raise NotImplementedError


class BhashiniULCAProvider(BaseSpeechProvider):
    """BHASHINI ULCA Pipeline Adapter (Conformer/Bodhan ASR + IITM/Bodhan TTS).

    Disabled by default: requires BHASHINI_USER_ID, BHASHINI_ULCA_API_KEY, and explicit
    BHASHINI_POC_ENABLED=1 (synthetic PoC only) or BHASHINI_COMMERCIAL_APPROVED=1.
    """

    name = "bhashini-ulca"

    def is_enabled(self) -> bool:
        has_creds = bool(os.environ.get("BHASHINI_USER_ID", "").strip() and os.environ.get("BHASHINI_ULCA_API_KEY", "").strip())
        approved = os.environ.get("BHASHINI_POC_ENABLED", "0") == "1" or os.environ.get("BHASHINI_COMMERCIAL_APPROVED", "0") == "1"
        return has_creds and approved

    def _compute_pipeline(self, task_type: str, lang_iso: str, input_payload: dict[str, Any]) -> dict[str, Any]:
        user_id = os.environ.get("BHASHINI_USER_ID", "").strip()
        api_key = os.environ.get("BHASHINI_ULCA_API_KEY", "").strip()
        pipeline_id = os.environ.get("BHASHINI_PIPELINE_ID", "64392f96daac500b55c543cd").strip()

        # 1. Pipeline config call to fetch active serviceId & callback URL
        cfg_body = {
            "pipelineTasks": [{"taskType": task_type, "config": {"language": {"sourceLanguage": lang_iso}}}],
            "pipelineRequestConfig": {"pipelineId": pipeline_id},
        }
        cfg_req = urllib.request.Request(
            "https://meity-auth.ulcacontrib.org/ulca/apis/v0/model/getModelsPipeline",
            data=json.dumps(cfg_body).encode("utf-8"),
            headers={"userID": user_id, "ulcaApiKey": api_key, "Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(cfg_req, timeout=10) as r:
            cfg = json.loads(r.read().decode("utf-8"))

        ep = cfg.get("pipelineInferenceAPIEndPoint") or {}
        cb_url = ep.get("callbackUrl")
        auth_hdr = ep.get("inferenceApiKey") or {}
        tasks = cfg.get("pipelineResponseConfig") or []
        service_id = tasks[0]["config"][0]["serviceId"] if tasks and tasks[0].get("config") else ""
        if not cb_url or not service_id:
            raise RuntimeError("bhashini_model_unavailable_for_language")

        # 2. Inference compute call (zero persistent audio storage on Aastha servers)
        comp_body = {
            "pipelineTasks": [
                {
                    "taskType": task_type,
                    "config": {
                        "language": {"sourceLanguage": lang_iso},
                        "serviceId": service_id,
                        **({"audioFormat": input_payload.get("audioFormat", "wav"), "samplingRate": 16000} if task_type == "asr" else {"gender": input_payload.get("gender", "female")}),
                    },
                }
            ],
            "inputData": input_payload["inputData"],
        }
        comp_headers = {"Content-Type": "application/json"}
        if auth_hdr.get("name") and auth_hdr.get("value"):
            comp_headers[auth_hdr["name"]] = auth_hdr["value"]
        comp_req = urllib.request.Request(cb_url, data=json.dumps(comp_body).encode("utf-8"), headers=comp_headers, method="POST")
        with urllib.request.urlopen(comp_req, timeout=12) as r2:
            return json.loads(r2.read().decode("utf-8"))

    def transcribe(self, audio_b64: str, lang_iso: str, audio_format: str = "wav") -> dict[str, Any]:
        res = self._compute_pipeline("asr", lang_iso, {"audioFormat": audio_format, "inputData": {"audio": [{"audioContent": audio_b64}]}})
        out = (res.get("pipelineResponse") or [{}])[0].get("output") or [{}]
        return {"transcript": str(out[0].get("source") or "").strip(), "provider": self.name, "lang": lang_iso}

    def synthesize(self, text: str, lang_iso: str, gender: str = "female") -> dict[str, Any]:
        res = self._compute_pipeline("tts", lang_iso, {"gender": gender, "inputData": {"input": [{"source": text}]}})
        out = (res.get("pipelineResponse") or [{}])[0].get("audio") or [{}]
        return {"audioBase64": str(out[0].get("audioContent") or ""), "mime": "audio/wav", "provider": self.name, "lang": lang_iso}


class AI4BharatCloudEndpointProvider(BaseSpeechProvider):
    """Adapter for self-hosted/cloud-hosted AI4Bharat IndicConformer-600M (MIT) & Bodhan Indic-Speak.

    Disabled by default: requires INDIC_SPEECH_ENDPOINT_URL (independent cloud host, never owner's PC).
    """

    name = "ai4bharat-indic-speech"

    def is_enabled(self) -> bool:
        return bool(os.environ.get("INDIC_SPEECH_ENDPOINT_URL", "").strip())

    def _call(self, path: str, payload: dict[str, Any]) -> dict[str, Any]:
        base = os.environ.get("INDIC_SPEECH_ENDPOINT_URL", "").rstrip("/")
        token = os.environ.get("INDIC_SPEECH_API_TOKEN", "").strip()
        headers = {"Content-Type": "application/json"}
        if token:
            headers["Authorization"] = f"Bearer {token}"
        req = urllib.request.Request(f"{base}{path}", data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST")
        with urllib.request.urlopen(req, timeout=14) as r:
            return json.loads(r.read().decode("utf-8"))

    def transcribe(self, audio_b64: str, lang_iso: str, audio_format: str = "wav") -> dict[str, Any]:
        res = self._call("/asr", {"audio_base64": audio_b64, "language": lang_iso, "format": audio_format})
        return {"transcript": str(res.get("transcript") or "").strip(), "provider": self.name, "lang": lang_iso}

    def synthesize(self, text: str, lang_iso: str, gender: str = "female") -> dict[str, Any]:
        res = self._call("/tts", {"text": text, "language": lang_iso, "gender": gender})
        return {"audioBase64": str(res.get("audio_base64") or ""), "mime": res.get("mime", "audio/wav"), "provider": self.name, "lang": lang_iso}


def get_active_regional_speech_provider() -> BaseSpeechProvider | None:
    for provider in (AI4BharatCloudEndpointProvider(), BhashiniULCAProvider()):
        if provider.is_enabled():
            return provider
    return None


def get_speech_capabilities_payload() -> dict[str, Any]:
    active = get_active_regional_speech_provider()
    bhashini = BhashiniULCAProvider()
    ai4b = AI4BharatCloudEndpointProvider()
    return {
        "status": "ok",
        "expenditurePolicy": "INR_0_NO_PAID_SPEECH_ACTIVATION",
        "audioStoragePolicy": "zero_persistence_in_memory_only",
        "activeRegionalProvider": active.name if active else None,
        "languages": {
            "en-IN": {"asr": "browser-native", "tts": "browser-native", "verified": True},
            "hi-IN": {"asr": "browser-native", "tts": "browser-native", "verified": True},
            "doi-IN": {
                "asr": active.name if active else "unavailable_pending_provider_onboarding",
                "tts": active.name if active else "unavailable_pending_provider_onboarding",
                "verified": bool(active),
                "blocker": "" if active else "Browser Web Speech lacks native Dogri; BHASHINI production requires commercial onboarding & API credentials, and AI4Bharat IndicConformer/Indic-Speak requires independent cloud GPU/CPU hosting (₹0 free serverless host not yet provisioned).",
            },
            "ks-IN": {
                "asr": active.name if active else "unavailable_pending_provider_onboarding",
                "tts": active.name if active else "unavailable_pending_provider_onboarding",
                "verified": bool(active),
                "blocker": "" if active else "Browser Web Speech lacks native Kashmiri; BHASHINI production requires commercial onboarding & API credentials, and AI4Bharat IndicConformer/Indic-Speak requires independent cloud GPU/CPU hosting (₹0 free serverless host not yet provisioned).",
            },
        },
        "providers": {
            "browserNative": {"enabled": True, "languages": ["en-IN", "hi-IN"], "cost": "INR 0"},
            "bhashiniUlca": {
                "enabled": bhashini.is_enabled(),
                "models": ["Conformer / Bodhan Multilingual ASR (doi, ks)", "IITM / Bodhan Indic TTS (doi, ks)"],
                "commercialGate": "Requires BHASHINI_USER_ID + BHASHINI_ULCA_API_KEY + formal commercial approval (self-service portal is PoC only).",
            },
            "ai4bharatIndicSpeech": {
                "enabled": ai4b.is_enabled(),
                "models": ["ai4bharat/indic-conformer-600m-multilingual (MIT)", "bodhan-ai/indic-speak (Bodhan AI Open Model License, doi/ks Preview)"],
                "serverlessDeployStub": "deploy/modal_indic_speech.py",
                "hostingGate": "Deploy deploy/modal_indic_speech.py on Modal Starter free tier ($30/mo free credits, no credit card upfront, commercial permitted, scales to zero, never relies on owner's PC) and set INDIC_SPEECH_ENDPOINT_URL + INDIC_SPEECH_API_TOKEN.",
            },
        },
    }


@csrf_exempt
def serve_derma_dew_speech_capabilities(request):
    if not derma_dew_enabled(request):
        raise Http404
    resp = JsonResponse(get_speech_capabilities_payload())
    resp["Cache-Control"] = "no-store"
    resp["X-Robots-Tag"] = "noindex, nofollow"
    return resp


@csrf_exempt
def serve_derma_dew_speech_asr(request):
    if not derma_dew_enabled(request):
        raise Http404
    if request.method != "POST":
        return JsonResponse({"error": "method_not_allowed"}, status=405)

    origin = request.headers.get("Origin", "")
    if origin and request.get_host() not in origin:
        return JsonResponse({"error": "origin_mismatch"}, status=403)
    if request.body and len(request.body) > MAX_ASR_BODY_BYTES:
        return JsonResponse({"error": "audio_payload_too_large"}, status=413)

    try:
        body = json.loads(request.body.decode("utf-8")) if request.body else {}
    except (ValueError, UnicodeDecodeError):
        return JsonResponse({"error": "invalid_json"}, status=400)

    if not body.get("externalAudioConsent"):
        return JsonResponse({"error": "explicit_audio_consent_required"}, status=400)

    lang = str(body.get("lang") or "doi-IN")
    lang_iso = LANG_TO_ISO.get(lang)
    if not lang_iso:
        return JsonResponse({"error": "unsupported_language"}, status=400)

    mime = str(body.get("mime") or "audio/wav").split(";")[0].strip().lower()
    if mime not in ALLOWED_AUDIO_MIMES:
        return JsonResponse({"error": "invalid_audio_format"}, status=400)

    audio_b64 = str(body.get("audioBase64") or "").strip()
    if not audio_b64:
        return JsonResponse({"error": "empty_audio"}, status=400)
    try:
        raw = base64.b64decode(audio_b64, validate=True)
        if len(raw) < 64:
            return JsonResponse({"error": "invalid_audio_format"}, status=400)
    except Exception:
        return JsonResponse({"error": "invalid_audio_format"}, status=400)

    provider = get_active_regional_speech_provider()
    if provider is None:
        return JsonResponse(
            {
                "error": "regional_speech_provider_unavailable",
                "message": "No external Dogri/Kashmiri speech provider is activated yet. Please type in native script or Roman text, or switch to English/Hindi voice.",
                "capabilities": get_speech_capabilities_payload()["languages"].get(lang),
            },
            status=503,
        )

    try:
        fmt = "wav" if "wav" in mime else "webm" if "webm" in mime else "ogg"
        result = provider.transcribe(audio_b64, lang_iso, audio_format=fmt)
        resp = JsonResponse(result)
        resp["Cache-Control"] = "no-store"
        return resp
    except Exception as exc:
        return JsonResponse({"error": "provider_error", "detail": type(exc).__name__}, status=502)


@csrf_exempt
def serve_derma_dew_speech_tts(request):
    if not derma_dew_enabled(request):
        raise Http404
    if request.method != "POST":
        return JsonResponse({"error": "method_not_allowed"}, status=405)

    origin = request.headers.get("Origin", "")
    if origin and request.get_host() not in origin:
        return JsonResponse({"error": "origin_mismatch"}, status=403)
    if request.body and len(request.body) > MAX_TTS_BODY_BYTES:
        return JsonResponse({"error": "payload_too_large"}, status=413)

    try:
        body = json.loads(request.body.decode("utf-8")) if request.body else {}
    except (ValueError, UnicodeDecodeError):
        return JsonResponse({"error": "invalid_json"}, status=400)

    lang = str(body.get("lang") or "doi-IN")
    lang_iso = LANG_TO_ISO.get(lang)
    text = str(body.get("text") or "").strip()[:500]
    if not lang_iso or not text:
        return JsonResponse({"error": "invalid_request"}, status=400)

    provider = get_active_regional_speech_provider()
    if provider is None:
        return JsonResponse(
            {
                "error": "regional_tts_provider_unavailable",
                "message": "No external Dogri/Kashmiri voice synthesis provider is activated yet.",
            },
            status=503,
        )

    try:
        result = provider.synthesize(text, lang_iso)
        resp = JsonResponse(result)
        resp["Cache-Control"] = "no-store"
        return resp
    except Exception as exc:
        return JsonResponse({"error": "provider_error", "detail": type(exc).__name__}, status=502)
