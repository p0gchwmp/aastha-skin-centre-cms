# Dogri (`doi-IN`) & Kashmiri (`ks-IN`) Voice Activation Guide

**Status at Phase 10.1D Release Freeze:** **INACTIVE (Blocked Pending External Credentials / Hosting)**  
**Current Verified Voice Support:** Indian English (`en-IN`) and Hindi (`hi-IN`) via browser-native Web Speech API (`₹0`, zero external audio transmission).  
**Text Support:** English, Hindi, Hinglish, Roman/Devanagari Dogri, and Roman/Perso-Arabic Kashmiri text are active; native-speaker review remains required for public clinical wording.

Live runtime capability status is always exposed honestly at `/__derma-dew/speech/capabilities/`:
- `providers.browserNative.enabled = true` (`en-IN`, `hi-IN`)
- `providers.bhashiniUlca.enabled = false`
- `providers.ai4bharatIndicSpeech.enabled = false`

Derma Dew never silently falls back to unauthorized public demo endpoints and never depends on the owner's personal computer remaining powered on.

---

## Option A — Serverless AI4Bharat IndicConformer + Bodhan Indic-Speak (`deploy/modal_indic_speech.py`)

### 1. Verified Models & Licensing
| Component | Model | Licence | Notes |
|---|---|---|---|
| **Multilingual ASR** | `ai4bharat/indic-conformer-600m-multilingual` | **MIT License** (commercial use permitted) | Supports Dogri (`doi`) & Kashmiri (`ks`); gated download requires free Hugging Face licence acceptance. |
| **Multilingual TTS** | `bodhan-ai/indic-speak` | **Bodhan AI Open Model License** | Dogri & Kashmiri voices are currently **Preview** — review output pronunciation and licence terms before enabling for public medical patients. |

### 2. Hosting & Cost Policy (`₹0` Target)
- **Host:** Modal Serverless (`Starter` free tier includes **$30/month** free serverless compute credits; containers scale to zero when idle and do not require the owner's PC).
- **Cost Safeguard:** At light clinic voice traffic, on-demand inference stays within the $30/month free credit (`₹0` out-of-pocket). Set a hard **$0 overage / spend limit** in the Modal billing dashboard so usage pauses rather than incurring unexpected charges; any paid compute upgrade requires explicit owner approval.

### 3. Account & Credential Requirements
1. Create a **Hugging Face** account, accept the model licence terms for `ai4bharat/indic-conformer-600m-multilingual` (and `bodhan-ai/indic-speak`), and generate a read-only `HF_TOKEN`.
2. Create a **Modal** account and authenticate locally (`modal setup`).
3. Create two Modal secrets (`huggingface-secret` with `HF_TOKEN`, and `aastha-speech-auth` with a strong random `INDIC_SPEECH_API_TOKEN`).
4. Deploy the already-written serverless adapter:
   ```bash
   modal deploy deploy/modal_indic_speech.py
   ```
5. Store the resulting HTTPS endpoint and bearer token **strictly in server-side environment variables** (never in Git, JS, templates, or logs):
   ```dotenv
   INDIC_SPEECH_ENDPOINT_URL=https://<your-modal-workspace>--aastha-indic-speech-api.modal.run
   INDIC_SPEECH_API_TOKEN=<strong-random-token>
   ```

---

## Option B — Official BHASHINI (DIBD / ULCA) Production API

### 1. Models & Commercial Licensing Gate
- **Models:** BHASHINI Conformer / Bodhan Multilingual ASR (`doi`, `ks`) and IIT Madras / Bodhan Indic TTS (`doi`, `ks`).
- **Commercial Restriction:** The self-service BHASHINI ULCA portal is strictly **Proof-of-Concept / Evaluation only**. Commercial healthcare website usage requires formal onboarding and written production approval from **Digital India BHASHINI Division (DIBD)**.

### 2. Account & Credential Requirements
1. Complete official DIBD BHASHINI commercial onboarding for Aastha Skin & Dermato-Cosmetic Centre.
2. Obtain production server-side credentials and configure them strictly in server environment variables (never in client code or Git):
   ```dotenv
   BHASHINI_USER_ID=<official-bhashini-user-id>
   BHASHINI_ULCA_API_KEY=<official-ulca-api-key>
   ```

---

## Privacy & Patient Consent Restrictions (Mandatory for Both Options)
1. **Zero Audio Persistence:** `home/studio_v4_speech.py` processes audio strictly in memory (`audioStoragePolicy: "zero_persistence_in_memory_only"`) and never writes visitor voice clips to disk, database, or logs.
2. **Explicit Visitor Consent:** Derma Dew's microphone consent panel requires explicit per-session opt-in before transmitting any visitor voice recording to an external ASR endpoint.
3. **Privacy Policy Disclosure:** Before enabling either external speech provider on a public host, update Aastha's website privacy notice to name the active speech processor (Modal/AI4Bharat or DIBD BHASHINI), confirm zero retention, and advise visitors not to dictate personal identifiers or sensitive medical history via voice.
4. **No Sensitive Clinical Routing:** Voice transcripts still pass through `inspect_privacy_and_clinical_safety()` before any external LLM request.

---

## Post-Activation Verification Checklist (Synthetic Audio Only)
1. Confirm `GET /__derma-dew/speech/capabilities/` reports `"enabled": true` for the activated provider and `"verified": true` for `doi-IN` / `ks-IN`.
2. Test synthetic non-sensitive Dogri (`"Paloura clinic di timings kinni ae?"`) and Kashmiri (`"Consultation fee kootah chhu?"`) clips through `/__derma-dew/speech/asr/` and `/__derma-dew/speech/tts/`.
3. Verify graceful fallback back to text + browser-native `en-IN`/`hi-IN` if the endpoint times out or free credits pause.
