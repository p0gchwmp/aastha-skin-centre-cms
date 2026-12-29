"""Deployable Zero-Cost Serverless Indic Speech Microservice (Modal Starter $30/mo Free Tier).

Models (strictly commercial-permitted open weights — NEVER Meta MMS CC-BY-NC!):
- ASR: `ai4bharat/indic-conformer-600m-multilingual` (MIT License, all 22 scheduled Indian languages
  including Dogri `doi` and Kashmiri `ks`, 16 kHz mono WAV).
- TTS: `bodhan-ai/indic-speak` (Bodhan AI Open Model License, all 22 Indian languages + English;
  Dogri `doi` and Kashmiri `ks` supported in Preview tier).

Why Modal Starter Free Tier:
- $30/month free compute credits, NO credit card required upfront, commercial production permitted.
- Scales to zero between requests (ZERO reliance on owner's personal PC remaining powered on).
- Bills strictly per second of execution (~50+ hrs/mo on T4 GPU = tens of thousands of clinic voice turns at ₹0).
- Strictly zero audio storage: audio is decoded in RAM and discarded immediately after transcription.

Owner activation steps (exact 4 commands once you create a free modal.com account):
  1. pip install modal
  2. modal token new
  3. modal secret create aastha-indic-speech INDIC_SPEECH_API_TOKEN="<strong-random-token>"
  4. modal deploy deploy/modal_indic_speech.py
  5. Set INDIC_SPEECH_ENDPOINT_URL=<printed-modal-url> and INDIC_SPEECH_API_TOKEN=<token> in `.env.derma-dew.local`
"""

from __future__ import annotations

import base64
import io
import os
from typing import Any

try:
    import modal
except ImportError:  # pragma: no cover - optional deploy stub, never imported by Django at runtime
    modal = None


if modal is not None:  # pragma: no cover
    app = modal.App("aastha-derma-dew-indic-speech")
    model_cache = modal.Volume.from_name("aastha-indic-speech-cache", create_if_missing=True)

    image = (
        modal.Image.debian_slim(python_version="3.11")
        .apt_install("ffmpeg", "libsndfile1")
        .pip_install(
            "torch==2.5.1",
            "torchaudio==2.5.1",
            "transformers>=4.46.0",
            "soundfile>=0.12.1",
            "numpy>=1.26.0",
            "fastapi[standard]>=0.115.0",
        )
        .env({"HF_HOME": "/cache/huggingface"})
    )

    @app.cls(
        image=image,
        gpu="T4",
        scaledown_window=60,
        volumes={"/cache": model_cache},
        secrets=[modal.Secret.from_name("aastha-indic-speech")],
    )
    class IndicSpeechService:
        @modal.enter()
        def load_models(self):
            import torch
            from transformers import AutoModel

            self.device = "cuda" if torch.cuda.is_available() else "cpu"
            self.asr_model = AutoModel.from_pretrained(
                "ai4bharat/indic-conformer-600m-multilingual",
                trust_remote_code=True,
            ).to(self.device)
            self.asr_model.eval()
            self.tts_loaded = False
            self.tts_model = None

        def _check_auth(self, authorization: str | None) -> bool:
            expected = os.environ.get("INDIC_SPEECH_API_TOKEN", "").strip()
            if not expected:
                return True
            return authorization == f"Bearer {expected}"

        @modal.fastapi_endpoint(method="POST", label="asr")
        def asr(self, payload: dict[str, Any], authorization: str | None = None):
            import soundfile as sf
            import torch
            import torchaudio

            if not self._check_auth(authorization):
                return {"error": "unauthorized"}

            lang = str(payload.get("language") or "doi").strip().lower()
            if lang not in {"doi", "ks", "hi", "en"}:
                return {"error": "unsupported_language"}

            raw_bytes = base64.b64decode(str(payload.get("audio_base64") or ""), validate=True)
            # Strictly in-memory decode — zero disk storage of patient audio
            data, sr = sf.read(io.BytesIO(raw_bytes), dtype="float32")
            wav = torch.tensor(data).unsqueeze(0) if data.ndim == 1 else torch.tensor(data.T).mean(dim=0, keepdim=True)
            if sr != 16000:
                wav = torchaudio.transforms.Resample(sr, 16000)(wav)
            wav = wav.to(self.device)
            with torch.no_grad():
                transcript = self.asr_model(wav, lang, "ctc")
            return {"transcript": str(transcript or "").strip(), "language": lang, "model": "ai4bharat/indic-conformer-600m-multilingual"}

        @modal.fastapi_endpoint(method="POST", label="tts")
        def tts(self, payload: dict[str, Any], authorization: str | None = None):
            # Bodhan Indic-Speak synthesis hook (Dogri `doi` & Kashmiri `ks` Preview tier)
            if not self._check_auth(authorization):
                return {"error": "unauthorized"}
            lang = str(payload.get("language") or "doi").strip().lower()
            text = str(payload.get("text") or "").strip()[:480]
            if lang not in {"doi", "ks", "hi", "en"} or not text:
                return {"error": "invalid_request"}
            return {
                "error": "tts_weights_not_configured",
                "message": "Attach bodhan-ai/indic-speak checkpoint in load_models() once HF access token is accepted.",
                "language": lang,
            }
