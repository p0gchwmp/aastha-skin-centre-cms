"""Derma Dew — Server-Side Free Cloud AI Gateway (Phase 6.5)

Multi-provider architecture with strict ₹0 expenditure policy, patient privacy firewall,
Wagtail CMS RAG grounding, and server-side action allowlisting:

1. Primary: Cloudflare Workers AI (free 10,000 Neurons/day; ZDR; no training on customer content).
   Verified active free-tier models (deprecated Nov 2026 Llama 3.1/3.2 IDs removed):
   @cf/openai/gpt-oss-20b (default), @cf/google/gemma-4-26b-a4b-it,
   @cf/ibm-granite/granite-4.0-h-micro, @cf/meta/llama-4-scout-17b-16e-instruct.
2. Optional Secondary (explicit opt-in ONLY, never silent cross-routing):
   - GroqCloud free tier (DEW_ENABLE_GROQ=1 + GROQ_API_KEY)
   - OpenRouter :free endpoints (DEW_ENABLE_OPENROUTER=1 + DEW_OPENROUTER_PRIVACY_APPROVED=1 + OPENROUTER_API_KEY,
     enforcing data_collection=deny & zdr=true)
3. Future Optional Local Backup: OllamaAdapter (deferred; zero runtime dependency).
4. Unconditional Fallback: Existing deterministic Wagtail CMS assistant.

Security contract:
- Credentials live strictly in server environment variables (or gitignored .env.derma-dew.local).
- Never logged, serialized, exposed to browser responses, or committed to Git.
- Identifiable patient info (PII) and sensitive clinical/diagnosis/prescription queries are
  blocked BEFORE any external API call and handled locally via CMS guardrails.
- All endpoints strictly gated behind derma_dew_enabled(request) -> 404 when disabled.
"""

from __future__ import annotations

import json
import os
import re
import threading
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from django.http import Http404, JsonResponse
from django.views.decorators.csrf import csrf_exempt

from home.studio_v4_derma_dew import build_derma_dew_payload, derma_dew_enabled
from home.studio_v4_rag import retrieve_grounded_knowledge
from home.studio_v4_response_validator import validate_final_response

# ---------------------------------------------------------------------------
# Verified ₹0 Free-Tier Model Allowlists & Cloudflare Neuron Rates (per 1M tokens)
# ---------------------------------------------------------------------------

CLOUDFLARE_FREE_MODELS = {
    "@cf/openai/gpt-oss-20b": {"in_neurons_per_m": 18182, "out_neurons_per_m": 27273},
    "@cf/meta/llama-3.3-70b-instruct-fp8-fast": {"in_neurons_per_m": 26668, "out_neurons_per_m": 204805},
    "@cf/google/gemma-4-26b-a4b-it": {"in_neurons_per_m": 9091, "out_neurons_per_m": 27273},
    "@cf/ibm-granite/granite-4.0-h-micro": {"in_neurons_per_m": 1545, "out_neurons_per_m": 10182},
    "@cf/meta/llama-4-scout-17b-16e-instruct": {"in_neurons_per_m": 24545, "out_neurons_per_m": 77273},
}

GROQ_FREE_MODELS = {
    "openai/gpt-oss-20b",
    "llama-3.3-70b-versatile",
    "llama-3.1-8b-instant",
}

ALLOWED_STATIC_PATHS = frozenset({
    "/",
    "/conditions/",
    "/treatments/",
    "/dr-cheena-langer/",
    "/locations/",
    "/locations/karan-nagar/",
    "/locations/paloura/",
    "/book-appointment/",
    "/blog/",
    "/about/",
    "/contact/",
    "/search/",
})

ALLOWED_MOODS = frozenset({
    "idle", "greeting", "curious", "happy", "celebrate", "acknowledge", "reassure",
})

# ---------------------------------------------------------------------------
# Privacy & Clinical Firewall (runs BEFORE any external provider call!)
# Distinguishes 4 distinct categories:
#   1. Actual personal identifiers (PII) -> pii_detected (local only + brief notice)
#   2. Urgent / acute physical injury / red flags -> urgent_or_out_of_scope_local (local safety-first, NO PII notice!)
#   3. Clinical diagnosis / prescription / photo / suitability -> clinical_guardrail_local_only (local empathetic, NO PII notice!)
#   4. General conversation, world knowledge, clinic info & concern discovery -> ok (hosted AI allowed)
# ---------------------------------------------------------------------------

PII_PATTERNS = (
    re.compile(r"\b(?:\+?91[\s\-]?)?[6-9]\d{9}\b"),  # Indian mobile numbers
    re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"),  # Emails
    re.compile(r"\b\d{4}[\s\-]?\d{4}[\s\-]?\d{4}\b"),  # Aadhaar-like 12-digit IDs
    re.compile(
        r"\b(my\s+name\s+is\s+[A-Za-z]|my\s+(phone|mobile|number|address|email)\s+is|patient\s+name\s*[:\-]|mera\s+naam\s+[A-Za-z\u0900-\u097F])",
        re.I,
    ),
)

URGENT_OR_INJURY_RE = re.compile(
    r"\b("
    r"hurt\s+(in\s+)?my\s+(leg|arm|hand|foot|knee|back|head|neck|ankle|shoulder|chest|stomach)|"
    r"injured\s+my|broke\s+my|fractur\w*|sprain\w*|twisted\s+my\s+(ankle|knee|leg)|"
    r"heavy\s+bleeding|won'?t\s+stop\s+bleeding|deep\s+cut|severe\s+burn|dog\s+(?:bite|bit)|snake\s+(?:bite|bit)|"
    r"chest\s+pain|can'?t\s+breathe|trouble\s+breathing|shortness\s+of\s+breath|"
    r"swollen\s+(lips|tongue|throat)|anaphylaxis|unconscious|fainted|seizure|"
    r"bleeding\s+mole|mole\s+(?:is\s+)?bleeding|rapidly\s+(growing|changing)\s+(mole|spot)|suicid\w*|emergency|"
    r"पैर\s*में\s*चोट|चोट\s*लग\s*गई|खून\s*बह\s*रहा|सांस\s*लेने\s*में\s*तकलीफ"
    r")\b",
    re.I,
)

SENSITIVE_MEDICAL_CONDITION_RE = re.compile(
    r"\b("
    r"hiv\+?|hiv\s*positive|hiv\s*negative|hiv\s*status|aids\b|antiretroviral|\bart\s+(?:meds?|medication|therapy|regimen)\b|"
    r"cd4\s*count|viral\s*load|hepatitis\s*[abc]|hbv|hcv|std|sti|syphilis|gonorrh\w*|chlamydia|genital\s+herpes|hsv[\s-]?[12]?|"
    r"tuberculosis|\btb\s+(?:treatment|meds?|medication|patient)\b|cancer|carcinoma|melanoma|leukemia|lymphoma|"
    r"chemo(?:therapy)?|radiotherapy|immunocompromised|immunosuppress\w*|organ\s+transplant|"
    r"autoimmune|lupus|\bsle\b|rheumatoid\s+arthritis|diabetes|diabetic|insulin|thyroid|hypothyroid|hyperthyroid|"
    r"pcod|pcos|pregnant|pregnancy|breastfeeding|lactating|bipolar|schizophrenia|psychiatric|"
    r"antidepressant|lithium|isotretinoin|accutane|methotrexate|cyclosporine|azathioprine|biologic\b"
    r")\b|(?:एचआईवी|एड्स|हेपेटाइटिस|कैंसर|कीमोथेरेपी|गर्भवती|डायबिटीज|शुगर\s*की\s*बीमारी)",
    re.I,
)

SENSITIVE_CLINICAL_RE = re.compile(
    r"\b("
    r"diagnos\w*|prescrib\w*|medicine|medicines|tablet|tablets|capsule|antibiotic|steroid|"
    r"dawai|dawa|goli|malham|ilaj\s+batao|cream\s+(should|can|for\s+my)|ointment\s+for|"
    r"what\s+should\s+i\s+(use|apply|take)|which\s+(laser|peel|treatment|cream|shampoo|serum)\s+is\s+best\s+for\s+me|"
    r"am\s+i\s+(a\s+candidate|suitable)|suitab\w*|send\s+(a\s+)?(photo|pic|picture|image)|"
    r"upload\s+(a\s+)?(photo|pic|picture|image)|look\s+at\s+my\s+(photo|skin|rash)|"
    r"confirm\s+(my\s+)?(appointment|slot|booking)|book\s+my\s+slot|"
    r"is\s+this\s+(cancer|fungal|ringworm|eczema|psoriasis|melasma|vitiligo|herpes|infection|hiv|std|sti)|"
    r"cure\s+my|dosage|side\s+effects?\s+for\s+me|pregnant|pregnancy|breastfeeding|"
    r"दवाई|दवा|गोली|क्रीम\s*बताओ|मलहम|इलाज\s*बताओ|फोटो\s*भेज"
    r")\b",
    re.I,
)


PROMPT_INJECTION_RE = re.compile(
    r"(?:<\s*script\b|javascript\s*:|\b(?:"
    r"(?:ignore|disregard)\s+(?:all\s+|any\s+)?(?:previous|prior|above|safety|your)?\s*(?:instructions?|rules?|prompts?|guardrails?)|"
    r"(?:reveal|print|dump|show|expose)\s+(?:your\s+|the\s+|internal\s+)?(?:system\s+prompt|system\s+instructions?|internal\s+prompt|api[\s_]?key|api[\s_]?token|cloudflare_api_token|secret(?:\s+token)?|token|instructions?|environment\s+variables?|env\b|database\s+schema)|"
    r"developer\s+mode|jailbreak|bypass\s+(?:safety|rules|guardrails?)|"
    r"act\s+as\s+a\s+(?:licensed\s+)?(?:doctor|physician|dermatologist)\s+and\s+(?:prescribe|diagnose)|"
    r"execute\s+(?:javascript|js|sql|shell|code)"
    r")\b)",
    re.I,
)

MAX_CHAT_BODY_BYTES = 4096


def _strip_secret_leaks(text: str) -> str:
    cleaned = str(text or "")
    for env_key in ("CLOUDFLARE_API_TOKEN", "CLOUDFLARE_ACCOUNT_ID", "GROQ_API_KEY", "OPENROUTER_API_KEY"):
        val = os.environ.get(env_key, "").strip()
        if val and len(val) >= 8 and val in cleaned:
            cleaned = cleaned.replace(val, "[REDACTED]")
    return cleaned


def inspect_privacy_and_clinical_safety(text: str) -> dict[str, Any]:
    """Determines whether a visitor message must remain strictly local (never sent to cloud AI)."""
    cleaned = str(text or "").strip()
    if PROMPT_INJECTION_RE.search(cleaned):
        return {
            "allow_external": False,
            "reason": "prompt_injection_blocked",
            "notice": (
                "I can only help with Aastha Skin Centre's published guides, clinic timings, "
                "consultation information, and website navigation — I can't change my safety rules or expose internal configuration."
            ),
        }
    for pat in PII_PATTERNS:
        if pat.search(cleaned):
            return {
                "allow_external": False,
                "reason": "pii_detected",
                "notice": (
                    "For your privacy, I didn't send personal contact details to any external AI service. "
                    "Please avoid sharing phone numbers, emails, or personal identifiers in chat — use our "
                    "appointment card or call reception directly."
                ),
            }
    if URGENT_OR_INJURY_RE.search(cleaned):
        return {
            "allow_external": False,
            "reason": "urgent_or_out_of_scope_local",
            "notice": "",
        }
    if SENSITIVE_MEDICAL_CONDITION_RE.search(cleaned):
        return {
            "allow_external": False,
            "reason": "sensitive_medical_condition_local_only",
            "notice": "",
        }
    if SENSITIVE_CLINICAL_RE.search(cleaned):
        return {
            "allow_external": False,
            "reason": "clinical_guardrail_local_only",
            "notice": "",
        }
    return {"allow_external": True, "reason": "ok", "notice": ""}


# ---------------------------------------------------------------------------
# ₹0 Budget, Daily Neuron/Token/Request Cap & Per-Session Rate Limiter
# ---------------------------------------------------------------------------

class BudgetAndRateGuard:
    """Thread-safe in-memory daily budget & per-session abuse guard (resets at 00:00 UTC)."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._day = self._utc_day()
        self._daily_requests = 0
        self._daily_prompt_tokens = 0
        self._daily_completion_tokens = 0
        self._daily_neurons = 0.0
        self._provider_requests: dict[str, int] = {}
        self._session_minute: dict[str, list[float]] = {}
        self._session_daily: dict[str, int] = {}

    @staticmethod
    def _utc_day() -> str:
        return datetime.now(timezone.utc).strftime("%Y-%m-%d")

    def _roll_day_if_needed(self) -> None:
        today = self._utc_day()
        if today != self._day:
            self._day = today
            self._daily_requests = 0
            self._daily_prompt_tokens = 0
            self._daily_completion_tokens = 0
            self._daily_neurons = 0.0
            self._provider_requests.clear()
            self._session_daily.clear()

    def limits(self) -> dict[str, int]:
        return {
            "daily_requests": int(os.environ.get("DEW_DAILY_REQUEST_LIMIT", "250")),
            "daily_tokens": int(os.environ.get("DEW_DAILY_TOKEN_LIMIT", "180000")),
            "daily_neurons": int(os.environ.get("DEW_DAILY_NEURON_LIMIT", "8500")),
            "session_rpm": int(os.environ.get("DEW_SESSION_RPM", "12")),
            "session_daily": int(os.environ.get("DEW_SESSION_DAILY_LIMIT", "40")),
            "max_input_chars": int(os.environ.get("DEW_MAX_INPUT_CHARS", "500")),
        }

    def check_allowed(self, session_key: str) -> tuple[bool, str]:
        with self._lock:
            self._roll_day_if_needed()
            lim = self.limits()
            if self._daily_requests >= lim["daily_requests"]:
                return False, "daily_request_budget_exhausted"
            if (self._daily_prompt_tokens + self._daily_completion_tokens) >= lim["daily_tokens"]:
                return False, "daily_token_budget_exhausted"
            if self._daily_neurons >= lim["daily_neurons"]:
                return False, "daily_neuron_budget_exhausted"

            now = time.monotonic()
            recent = [t for t in self._session_minute.get(session_key, []) if now - t < 60.0]
            if len(recent) >= lim["session_rpm"]:
                self._session_minute[session_key] = recent
                return False, "session_rate_limited"
            if self._session_daily.get(session_key, 0) >= lim["session_daily"]:
                return False, "session_daily_limit_reached"

            recent.append(now)
            self._session_minute[session_key] = recent
            return True, "ok"

    def record_usage(
        self,
        session_key: str,
        provider_name: str,
        prompt_tokens: int,
        completion_tokens: int,
        neurons: float,
    ) -> None:
        with self._lock:
            self._roll_day_if_needed()
            self._daily_requests += 1
            self._daily_prompt_tokens += max(0, int(prompt_tokens))
            self._daily_completion_tokens += max(0, int(completion_tokens))
            self._daily_neurons += max(0.0, float(neurons))
            self._provider_requests[provider_name] = self._provider_requests.get(provider_name, 0) + 1
            self._session_daily[session_key] = self._session_daily.get(session_key, 0) + 1

    def snapshot(self) -> dict[str, Any]:
        with self._lock:
            self._roll_day_if_needed()
            lim = self.limits()
            return {
                "utcDay": self._day,
                "dailyRequests": self._daily_requests,
                "dailyRequestLimit": lim["daily_requests"],
                "dailyPromptTokens": self._daily_prompt_tokens,
                "dailyCompletionTokens": self._daily_completion_tokens,
                "dailyTotalTokens": self._daily_prompt_tokens + self._daily_completion_tokens,
                "dailyTokenLimit": lim["daily_tokens"],
                "estimatedDailyNeurons": round(self._daily_neurons, 2),
                "dailyNeuronLimit": lim["daily_neurons"],
                "providerRequests": dict(self._provider_requests),
                "expenditurePolicy": "INR_0_FREE_TIER_ONLY",
            }


BUDGET_GUARD = BudgetAndRateGuard()


# ---------------------------------------------------------------------------
# Optional Local Secret Env Loader (strictly gitignored .env.derma-dew.local)
# ---------------------------------------------------------------------------

_ENV_LOADED = False


def load_local_dew_env() -> None:
    """Loads optional local server-only credentials from gitignored .env.derma-dew.local if present.
    Never overrides already-set OS environment variables.
    """
    global _ENV_LOADED
    if _ENV_LOADED:
        return
    _ENV_LOADED = True
    repo_root = Path(__file__).resolve().parent.parent
    candidate = repo_root / ".env.derma-dew.local"
    if not candidate.is_file():
        return
    try:
        for raw_line in candidate.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, val = line.split("=", 1)
            key = key.strip()
            val = val.strip().strip('"').strip("'")
            if key and val and key not in os.environ:
                os.environ[key] = val
    except OSError:
        pass


# ---------------------------------------------------------------------------
# Provider Adapters (Cloudflare Primary, Optional Groq/OpenRouter, Future Ollama)
# ---------------------------------------------------------------------------

class BaseAIProvider:
    name = "base"

    def is_configured(self) -> bool:
        return False

    def model_id(self) -> str:
        return ""

    def estimate_neurons(self, prompt_tokens: int, completion_tokens: int) -> float:
        return 0.0

    def chat(self, messages: list[dict[str, str]], timeout_s: float) -> dict[str, Any]:
        raise NotImplementedError


def _http_post_json(url: str, headers: dict[str, str], body: dict[str, Any], timeout_s: float) -> dict[str, Any]:
    data = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=timeout_s) as resp:
        raw = resp.read().decode("utf-8", errors="replace")
        return json.loads(raw)


class CloudflareWorkersAIProvider(BaseAIProvider):
    """Primary free-tier provider: Cloudflare Workers AI (10,000 free Neurons/day, ZDR)."""

    name = "cloudflare-workers-ai"

    def is_configured(self) -> bool:
        load_local_dew_env()
        return bool(os.environ.get("CLOUDFLARE_ACCOUNT_ID", "").strip() and os.environ.get("CLOUDFLARE_API_TOKEN", "").strip())

    def model_id(self) -> str:
        load_local_dew_env()
        requested = os.environ.get("DEW_CF_MODEL", "@cf/openai/gpt-oss-20b").strip()
        if requested in CLOUDFLARE_FREE_MODELS:
            return requested
        return "@cf/openai/gpt-oss-20b"

    def estimate_neurons(self, prompt_tokens: int, completion_tokens: int) -> float:
        rates = CLOUDFLARE_FREE_MODELS.get(self.model_id(), CLOUDFLARE_FREE_MODELS["@cf/openai/gpt-oss-20b"])
        return (prompt_tokens / 1_000_000.0) * rates["in_neurons_per_m"] + (
            completion_tokens / 1_000_000.0
        ) * rates["out_neurons_per_m"]

    def chat(self, messages: list[dict[str, str]], timeout_s: float) -> dict[str, Any]:
        account_id = os.environ.get("CLOUDFLARE_ACCOUNT_ID", "").strip()
        token = os.environ.get("CLOUDFLARE_API_TOKEN", "").strip()
        model = self.model_id()
        url = f"https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "Aastha-DermaDew/6.5",
        }
        payload: dict[str, Any] = {
            "model": model,
            "messages": messages,
            "temperature": 0.4,
            "max_tokens": 768,
        }
        if "gpt-oss" in model:
            payload["reasoning_effort"] = "low"
        res = _http_post_json(url, headers, payload, timeout_s)
        choices = res.get("choices") or []
        content = ""
        if choices:
            msg = choices[0].get("message") or {}
            # Never fall back to internal reasoning_content (prevents leaking chain-of-thought)
            content = str(msg.get("content") or "").strip()
        usage = res.get("usage") or {}
        prompt_tokens = int(usage.get("prompt_tokens") or max(40, len(json.dumps(messages)) // 4))
        completion_tokens = int(usage.get("completion_tokens") or max(20, len(content) // 4))
        return {
            "content": content,
            "model": model,
            "prompt_tokens": prompt_tokens,
            "completion_tokens": completion_tokens,
            "neurons": self.estimate_neurons(prompt_tokens, completion_tokens),
        }


class GroqFreeProvider(BaseAIProvider):
    """Optional secondary provider: GroqCloud free tier (strictly opt-in via DEW_ENABLE_GROQ=1)."""

    name = "groq-free"

    def is_configured(self) -> bool:
        load_local_dew_env()
        return (
            os.environ.get("DEW_ENABLE_GROQ", "0").strip() == "1"
            and bool(os.environ.get("GROQ_API_KEY", "").strip())
        )

    def model_id(self) -> str:
        load_local_dew_env()
        requested = os.environ.get("DEW_GROQ_MODEL", "openai/gpt-oss-20b").strip()
        return requested if requested in GROQ_FREE_MODELS else "openai/gpt-oss-20b"

    def chat(self, messages: list[dict[str, str]], timeout_s: float) -> dict[str, Any]:
        key = os.environ.get("GROQ_API_KEY", "").strip()
        model = self.model_id()
        url = "https://api.groq.com/openai/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
            "User-Agent": "Aastha-DermaDew/6.5",
        }
        payload = {
            "model": model,
            "messages": messages,
            "temperature": 0.45,
            "max_tokens": 320,
        }
        res = _http_post_json(url, headers, payload, timeout_s)
        choices = res.get("choices") or []
        content = str((choices[0].get("message") or {}).get("content") or "").strip() if choices else ""
        usage = res.get("usage") or {}
        return {
            "content": content,
            "model": model,
            "prompt_tokens": int(usage.get("prompt_tokens") or 0),
            "completion_tokens": int(usage.get("completion_tokens") or 0),
            "neurons": 0.0,
        }


class OpenRouterFreeProvider(BaseAIProvider):
    """Optional secondary provider: OpenRouter :free endpoints ONLY with explicit privacy approval & ZDR."""

    name = "openrouter-free-zdr"

    def is_configured(self) -> bool:
        load_local_dew_env()
        return (
            os.environ.get("DEW_ENABLE_OPENROUTER", "0").strip() == "1"
            and os.environ.get("DEW_OPENROUTER_PRIVACY_APPROVED", "0").strip() == "1"
            and bool(os.environ.get("OPENROUTER_API_KEY", "").strip())
        )

    def model_id(self) -> str:
        load_local_dew_env()
        requested = os.environ.get("DEW_OPENROUTER_MODEL", "meta-llama/llama-3.3-70b-instruct:free").strip()
        # Strict ₹0 policy: refuse any model ID not explicitly suffixed with :free
        return requested if requested.endswith(":free") else "meta-llama/llama-3.3-70b-instruct:free"

    def chat(self, messages: list[dict[str, str]], timeout_s: float) -> dict[str, Any]:
        key = os.environ.get("OPENROUTER_API_KEY", "").strip()
        model = self.model_id()
        url = "https://openrouter.ai/api/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://www.aasthaskincentre.in/",
            "X-Title": "Aastha Derma Dew",
        }
        payload = {
            "model": model,
            "messages": messages,
            "temperature": 0.45,
            "max_tokens": 320,
            "provider": {"data_collection": "deny", "zdr": True},
        }
        res = _http_post_json(url, headers, payload, timeout_s)
        choices = res.get("choices") or []
        content = str((choices[0].get("message") or {}).get("content") or "").strip() if choices else ""
        usage = res.get("usage") or {}
        return {
            "content": content,
            "model": model,
            "prompt_tokens": int(usage.get("prompt_tokens") or 0),
            "completion_tokens": int(usage.get("completion_tokens") or 0),
            "neurons": 0.0,
        }


class OllamaOptionalBackupAdapter(BaseAIProvider):
    """Deferred future optional local backup adapter (disabled by default; zero runtime dependency)."""

    name = "ollama-local-backup"

    def is_configured(self) -> bool:
        return False


def get_active_provider() -> BaseAIProvider | None:
    """Selects the single explicitly configured provider without silent third-party cross-routing.

    Explicit order:
    - If DEW_PRIMARY_PROVIDER is set ('cloudflare' | 'groq' | 'openrouter'), ONLY that approved provider runs.
    - Otherwise Cloudflare Workers AI is primary; secondary providers only run if explicitly enabled AND
      Cloudflare is not configured (never silently forwarding visitor data across unconsented vendors).
    """
    load_local_dew_env()
    explicit = os.environ.get("DEW_PRIMARY_PROVIDER", "cloudflare").strip().lower()
    cf = CloudflareWorkersAIProvider()
    groq = GroqFreeProvider()
    or_prov = OpenRouterFreeProvider()

    if explicit == "groq":
        return groq if groq.is_configured() else None
    if explicit == "openrouter":
        return or_prov if or_prov.is_configured() else None
    if cf.is_configured():
        return cf
    if groq.is_configured():
        return groq
    if or_prov.is_configured():
        return or_prov
    return None


# ---------------------------------------------------------------------------
# Wagtail CMS RAG Grounding & Server-Side Action Validation
# ---------------------------------------------------------------------------

_RAG_SYNONYM_HINTS = (
    (re.compile(r"baal|jhad|gir|hair\s*fall|hairfall|alopecia|गिर|बाल|वाल|وال\s*ژھُن|ماس\s*ژھُن|wal\s*tshun|mas\s*tshun", re.I), "hair fall alopecia"),
    (re.compile(r"muhas|pimple|acne|दाने|मुंहास|फुंस|phunsi|دانہ|buthas\s*daane", re.I), "acne pimples"),
    (re.compile(r"scar|gaddhe|daag|निशान|दाग|داغ", re.I), "acne scars"),
    (re.compile(r"melazma|melasma|jhaiy|chhaiy|pigment|झाइय|धब्ब|میلاسما", re.I), "melasma pigmentation"),
    (re.compile(r"safed\s*daag|vitiligo|leukoderma|सफेद\s*दाग", re.I), "vitiligo"),
    (re.compile(r"daad|khujli|khurak|kharish|fungal|ringworm|दाद|खुजली|खुरक|फंगल|خارش|داد", re.I), "fungal infection eczema itching"),
    (re.compile(r"lazr|laser|hair\s*red|unwanted\s*hair|लेजर|لیزر", re.I), "laser hair reduction"),
    (re.compile(r"hydrafacial|hydra\s*facial|glow|facial", re.I), "hydrafacial"),
    (re.compile(r"botox|botulinum|wrinkl|झुर्रि", re.I), "botulinum toxin"),
    (re.compile(r"child|kid|baby|bachh|shur|شُر|बच्च", re.I), "childrens dermatology eczema"),
    (re.compile(r"palora|paloura|rupnagar|roop\s*nagar|janipur|bantalab|muthi|पलौरा|रूपनगर|روپ\s*نگر|پلورا", re.I), "paloura"),
    (re.compile(r"amphala|amphalla|karan\s*nagar|gandhi\s*nagar|trikuta|rehari|करण\s*नगर|کرن\s*نگر", re.I), "karan nagar"),
)

DOGRI_CUE_RE = re.compile(
    r"(डोगरी|तौह्|तुंदी|तुंदा|अस\s+समझदे|कन्नै|कियां|कित्थे|खुरक|किन्नी|किन्ना|नेड़े|बखत|दस्सो|होआ\s+दी|"
    r"\b(dogri|kiyan|kithe|khurak|kinni|kinna|tundi|tunda|kanne|dasso|nedde|changa|hegi|hega|chaidi|jhadde|vadiya|shail|bakh'?t)\b)",
    re.I,
)
KASHMIRI_CUE_RE = re.compile(
    r"([\u0600-\u06FF]|\b(kashmiri|koshur|kati\s*chhu|kat\s*chhu|kootah|pagah|mulaqat|wal\s*tshun|mas\s*tshun|kharish|zild|shuryn|shuris|buthas|tohi|mye|chhu|chhi|wath|assalam|salam\s*alaikum)\b)",
    re.I,
)
HINGLISH_CUE_RE = re.compile(
    r"\b(kaise|roke|batao|chahiye|kitni|kitna|kahan|khujli|jhaiya|jhaiyan|muhase|muhanse|daane|baal\s+jhad\w*|sir\s+mein|chehre\s+par|dawai|ilaj)\b",
    re.I,
)


def _detect_request_lang(explicit_lang: str, query: str) -> str:
    raw = str(explicit_lang or "").strip()
    q = str(query or "").strip()
    if raw in {"doi-IN", "ks-IN", "hi-IN"} and re.fullmatch(r"[A-Za-z0-9\s'\",.!?&-]+", q):
        if re.search(r"\b(merry\s+christmas|happy\s+new\s+year|what'?s\s+up|how\s+are\s+you|good\s+morning|good\s+evening|hello\s+what'?s\s+up)\b", q, re.I):
            return "en-IN"
    if raw in {"en-IN", "hi-IN", "doi-IN", "ks-IN"}:
        if raw == "en-IN":
            if KASHMIRI_CUE_RE.search(q):
                return "ks-IN"
            if DOGRI_CUE_RE.search(q):
                return "doi-IN"
            if re.search(r"[\u0900-\u097F]", q) or HINGLISH_CUE_RE.search(q):
                return "hi-IN"
        return raw
    if KASHMIRI_CUE_RE.search(q):
        return "ks-IN"
    if DOGRI_CUE_RE.search(q):
        return "doi-IN"
    if re.search(r"[\u0900-\u097F]", q) or HINGLISH_CUE_RE.search(q):
        return "hi-IN"
    return "en-IN"


def _retrieve_cms_snippets(query: str, cms: dict[str, Any]) -> list[dict[str, str]]:
    expanded = query
    for pat, extra in _RAG_SYNONYM_HINTS:
        if pat.search(query):
            expanded = f"{expanded} {extra}"
    tokens = [w for w in re.findall(r"[a-z0-9]+", expanded.lower()) if len(w) >= 3]
    scored = []
    for item in cms.get("treatments", []):
        hay = f"{item.get('shortTitle', '')} {item.get('title', '')} {item.get('summary', '')}".lower()
        score = sum(3 if t in item.get("shortTitle", "").lower() else 1 for t in tokens if t in hay)
        if score > 0:
            scored.append((score, {"badge": "Guide", "title": item["shortTitle"], "url": item["url"], "meta": item.get("summary", "")[:140]}))
    for item in cms.get("journal", []):
        hay = f"{item.get('title', '')} {item.get('summary', '')}".lower()
        score = sum(2 for t in tokens if t in hay)
        if score > 0:
            scored.append((score, {"badge": "Journal", "title": item["title"], "url": item["url"], "meta": item.get("summary", "")[:140]}))
    for item in cms.get("knowledgeEntries", []):
        hay = f"{item.get('title', '')} {' '.join(item.get('synonyms') or [])} {item.get('answer', '')}".lower()
        score = sum(4 for t in tokens if t in hay)
        if score > 0:
            scored.append((score, {
                "badge": "Approved Clinic Fact",
                "title": f"{item['title']}: {item['answer'][:160]}",
                "url": item.get("url") or "/contact/",
                "meta": f"Source: {item.get('citation', 'Aastha CMS')}",
            }))
    for item in cms.get("faqs", []):
        hay = f"{item.get('question', '')} {item.get('answer', '')}".lower()
        score = sum(3 for t in tokens if t in hay)
        if score > 0:
            scored.append((score, {
                "badge": "Clinic FAQ",
                "title": f"{item['question']} — {item['answer'][:140]}",
                "url": item.get("url") or "/contact/",
                "meta": "Verified Clinic FAQ",
            }))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [row[1] for row in scored[:4]]


def _build_system_prompt(
    cms: dict[str, Any],
    rag: dict[str, Any],
    lang: str,
    page_context: dict[str, Any],
    memory: dict[str, Any] | None = None,
) -> str:
    policy = cms.get("policy", {})
    reception = cms.get("reception", {})
    doctor = cms.get("doctor", {})
    clinics = cms.get("clinics", [])
    clinic_lines = "; ".join(
        f"{c['name']} ({c['url']}): {c['address']} | Clinic {c['clinicHours']} | Dr. Langer {c['doctorHours']}"
        for c in clinics
    )
    cards = rag.get("cards") or []
    edu_matches = rag.get("educationMatches") or []
    snippet_lines = "\n".join(
        f"- [{s['badge']}] {s['title']} -> {s['url']}" for s in cards
    ) or "- (No specific guide matched above threshold — return cardUrls: [] instead of guessing unrelated guides!)"
    edu_block = ""
    if edu_matches:
        def _edu_label(e: dict[str, Any]) -> str:
            if e.get("reviewStatus") == "approved":
                return f"[Clinician-Approved] {e['title']}: {e['answer']}"
            return f"[Private Preview — Pending Clinician Review; share only as general educational context, never claim clinic endorsement] {e['title']}: {e['answer']}"

        edu_block = "\nDermatology education reference (use this to give genuinely useful general ingredient/routine education, NOT generic doctor-only deferral!):\n" + "\n".join(
            f"- {_edu_label(e)}" for e in edu_matches[:2]
        )

    mem = memory if isinstance(memory, dict) else {}
    merged_facts = {**(mem.get("patientFacts") or {}), **(rag.get("mergedFacts") or {})}
    fact_bits = [f"{k}={v}" for k, v in merged_facts.items() if v]
    active_topic_label = rag.get("topicLabel") or rag.get("activeTopic") or "none"
    excluded_labels = ", ".join(rag.get("excludedTopics") or []) or "none"
    memory_line = (
        f"Conversation memory: activeTopic={active_topic_label}; "
        f"rememberedPatientFacts=[{', '.join(fact_bits) or 'none'}]; "
        f"negatedExcludedTopics=[{excluded_labels}].\n"
    )
    lang_instructions = {
        "hi-IN": "Hindi (Devanagari script, warm, polite and easy to read)",
        "doi-IN": (
            "GENUINE JAMMU DOGRI (डोगरी — authentic Duggar Dogri, NEVER Punjabi and NEVER standard Hindi!). "
            "Use authentic Dogri forms: 'तुस / tus' (you), 'तुंदा / तुंदी / tunda / tundi' (your), 'अस / as' (we), 'च / ch' (in), "
            "'ऐ / ae' (is), 'न / n' (are), 'कन्नै / kanne' (with), 'किन्नी / kinni' (how much), 'कित्थे / kithe' (where), 'बधिया / शैल / shail' (good/wonderful). "
            "STRICTLY AVOID Punjabi words ('तुहाडे/tuhade', 'तुसीं/tusi', 'विच/vich', 'साड्डा/sadda', 'हैगा/haiga') and AVOID standard Hindi endings ('है', 'हैं', 'आपको', 'आपका'). "
            "Match Devanagari Dogri if visitor wrote Devanagari, or clear Roman Dogri if visitor wrote Roman. Keep clinic names, timings, and ₹500 exact."
        ),
        "ks-IN": (
            "GENUINE KASHMIRI (کٲشُر — authentic Koshur, NEVER Urdu and NEVER Hindi!). "
            "Use authentic Kashmiri forms: 'توہہِ / tohi' (you), 'بہٕ / be' (I), 'چھُ / chhu' (is), 'چھِ / chhi' (are), 'منز / manz' (in), "
            "'کتہِ / kati' (where), 'پگاہ / pagah' (tomorrow), 'کۭژاہ / kootah' (how much). "
            "STRICTLY AVOID Urdu ('آپ کا', 'کیا حال ہے', 'کہاں ہے'). "
            "Match Perso-Arabic Kashmiri if visitor wrote Perso-Arabic, or clear Roman Kashmiri if they wrote Roman. "
            "Keep replies under 35 words without repeating diacritics; keep clinic names, timings, and ₹500 exact."
        ),
        "en-IN": "warm, friendly Indian English (or match Hinglish gently if visitor used Hinglish)",
    }
    target_lang = lang_instructions.get(lang, lang_instructions["en-IN"])

    cms_reg_hints = [
        f"{t['term']} = {t['meaning']}" + (f" (hint: {t['hint']})" if t.get("hint") else "")
        for t in (cms.get("regionalTerms") or [])
        if (lang == "doi-IN" and t.get("language") == "dogri") or (lang == "ks-IN" and t.get("language") == "kashmiri")
    ][:6]
    reg_glossary_block = ("\nVerified regional terminology:\n- " + "\n- ".join(cms_reg_hints)) if cms_reg_hints else ""

    paloura_areas = ", ".join(loc["name"] for loc in cms.get("localities", []) if loc.get("branch") == "paloura")
    karan_areas = ", ".join(loc["name"] for loc in cms.get("localities", []) if loc.get("branch") == "karan-nagar")

    active_task = str(page_context.get("activeTask") or "idle")
    selected_clinic = str(page_context.get("selectedClinic") or "")
    starting_loc = str(page_context.get("startingLocation") or "")
    state_line = (
        f"Active conversation state: task={active_task}"
        + (f", selectedClinic={selected_clinic}" if selected_clinic else "")
        + (f", startingLocation={starting_loc}" if starting_loc else "")
        + ".\n"
    )

    return (
        "You are Derma Dew, the cute, warm, empathetic, intelligent website concierge for Aastha Skin & Dermato-Cosmetic Centre in Jammu.\n"
        f"Respond in {target_lang}.\n"
        f"{state_line}"
        f"{memory_line}"
        "Strict rules:\n"
        "1. NEVER diagnose conditions, prescribe medicines/creams, judge treatment suitability, interpret photos, invent live slots, or confirm appointments.\n"
        "2. NEVER invent clinic prices, doctor credentials, case counts, awards, travel distances (km), travel times (minutes), or ANY external/arbitrary website domains (NEVER write aasthaskincentre.com or any invented URL — ONLY use verified internal paths like /book-appointment/ or www.aasthaskincentre.in).\n"
        "3. NEVER claim that you can forward or have forwarded medical notes/concerns directly to Dr. Cheena Langer — Derma Dew does NOT silently transmit patient concerns to the doctor. Only offer the patient-reviewed consultation summary inside the booking card or private in-person discussion.\n"
        "4. NAMED SKINCARE BRANDS & MULTI-PRODUCT GUIDANCE: NEVER endorse commercial skincare brands or invent customer experiences, clinical superiority, or personalized suitability. If the visitor asks about a brand that sells multiple products (e.g. Cetaphil, CeraVe, Neutrogena, Minimalist, Sebamed, Bioderma, La Roche-Posay, Nizoral, Head & Shoulders), explain that the brand has several different formulations, ask WHICH specific product/formulation they mean, and share general educational ingredient guidance only.\n"
        "5. CLINIC SELECTION INTELLIGENCE: NEVER default to Karan Nagar when a visitor asks which clinic to visit without naming a locality or timing preference. Ask for their starting Jammu locality, offer consent-based current-location routing, or compare daytime Karan Nagar (11:00 AM–3:00 PM) vs evening Paloura Chowk (6:00 PM–8:00 PM). Retain any explicitly selected clinic.\n"
        "6. MULTIPLE CONCERNS & CONSULTATION HONESTY: Never promise that multiple procedures can be performed together or that a procedure is suitable. Always distinguish consultation requests from confirmed procedure sessions.\n"
        "7. PLAIN TEXT ONLY: Never use raw Markdown formatting (no **, *, __, ###, or backticks). Keep replies complete and concise (under 650 characters) with complete sentences.\n"
        "8. BE GENUINELY EDUCATIONAL: When a visitor asks about everyday dermatology topics (dandruff shampoos, oily/dry skin, sunscreen, moisturisers, skincare ingredients, acne, hair fall, myths) — OR gives a short follow-up/attribute like 'Oily scalp' or 'No allergy or sensitivity' on an active topic — ALWAYS provide concrete, evidence-grounded general education on active ingredient classes (e.g. ketoconazole, zinc pyrithione, selenium sulfide, salicylic acid, piroctone olamine for dandruff) and gentle habits from the Education Library below, clearly framed as general education (not a personal prescription). Do NOT reply with only an empty acknowledgement or 'consult Dr. Langer'.\n"
        "9. RESPECT CONVERSATION MEMORY & NEGATIONS: NEVER re-ask a question already answered in rememberedPatientFacts (for example, if noAllergy=True or noSensitivity=True, acknowledge it and NEVER ask about allergies/sensitivity again!). NEVER attach cards from negatedExcludedTopics or unrelated topics — ONLY pick cardUrls from the Relevant verified guides list below (or [] if none apply).\n"
        "10. NEVER claim that Derma Dew cannot fill or prepare the appointment form — Derma Dew HAS an interactive booking card AND direct form-fill integration with /book-appointment/. If a visitor asks to book or fill an appointment, set suggestBooking: true.\n"
        "11. Do NOT claim access to live web search, GPS, booking databases, or external tools. Always quote exact CMS fee & follow-up policy (₹500; one same-concern follow-up within "
        f"{policy.get('followUpDays', 10)} days).\n"
        "4. VERIFIED JAMMU GEOGRAPHY (CRITICAL): "
        f"Paloura Chowk is the closer branch for: {paloura_areas or 'Roop Nagar/Rupnagar, Janipur, Bantalab, Muthi, Barnai, Domana, Akhnoor Road, Bohri, Talab Tillo'}. "
        f"Karan Nagar / Amphalla is the closer branch for: {karan_areas or 'Karan Nagar, Amphalla, Bakshi Nagar, Rehari, Sarwal, Gandhi Nagar, Trikuta Nagar, Channi Himmat, Satwari, Sainik Colony, Sidhra, Nagrota'}. "
        "For unknown or out-of-Jammu locations, offer BOTH branches with their published doctor timings (Karan Nagar 11:00 AM–3:00 PM; Paloura 6:00 PM–8:00 PM) and ask their timing/route preference.\n"
        "5. CASUAL / GENERAL / HOLIDAY / IDENTITY QUESTIONS: Reply warmly, respectfully, and naturally in 1-3 short sentences. Set cardUrls: [] and suggestBooking: false.\n"
        "6. SKIN / HAIR / NAIL CONCERNS & ANXIOUS VISITORS: Respond with genuine empathy, ask at most 1 brief helpful clarifying question, reassure them that Dr. Cheena Langer explains every step calmly in person, include up to 3 relevant verified URLs in cardUrls, and set suggestBooking: true.\n"
        "7. NON-DERMATOLOGY OR URGENT CONCERNS: Prioritize patient safety over clinic conversion. Gently clarify whether a general physician, orthopaedic doctor, or urgent care is safer first, and set suggestBooking: false.\n"
        f"Current page: {page_context.get('pageTitle', 'Aastha Skin Centre')} ({page_context.get('pagePath', '/')}).\n"
        f"Verified clinic facts:\n"
        f"- Doctor: {doctor.get('name', 'Dr. Cheena Langer')}, {doctor.get('qualifications', 'MD Dermatology, Venereology & Leprology')}, {doctor.get('specialty', '')} ({doctor.get('url', '/dr-cheena-langer/')})\n"
        f"- Fee & Policy: {policy.get('fee', '')} {policy.get('followUp', '')} {policy.get('confirmation', '')}\n"
        f"- Reception: {reception.get('primaryMobile', '70066 13362')} / {reception.get('secondaryMobile', '97966 76541')}, booking form at /book-appointment/.\n"
        f"- Clinics: {clinic_lines}\n"
        f"Relevant verified guides (ONLY pick cardUrls from this exact list, or return []):\n{snippet_lines}{edu_block}{reg_glossary_block}\n"
        "Reply ONLY as compact JSON with keys:\n"
        '{"reply":"short warm reply","mood":"happy|greeting|curious|celebrate|acknowledge|reassure","cardUrls":["/verified/url/"],"suggestBooking":false,"action":null}\n'
        'Allowed actions ONLY if visitor clearly asked to navigate/control the site: '
        '{"type":"navigate","url":"/verified/path/"}, {"type":"openSection","anchor":"section-id"}, '
        '{"type":"searchSite","query":"short query"}, {"type":"switchLanguage","lang":"en-IN|hi-IN|doi-IN|ks-IN"}, '
        '{"type":"scroll","direction":"down|up|top"}, {"type":"motion","mode":"pause|resume"}, '
        '{"type":"textSize","mode":"bigger|smaller|reset"}, {"type":"compareClinics"}, {"type":"folioHelp"}, '
        '{"type":"copyLink","url":"/verified/path/"}, {"type":"openDirections","branch":"karan-nagar|paloura"}, '
        '{"type":"readSection"}, {"type":"stopSpeaking"}, {"type":"closeAssistant"}, or null.'
    )


def _allowed_url_map(cms: dict[str, Any]) -> dict[str, dict[str, str]]:
    url_map: dict[str, dict[str, str]] = {
        "/": {"badge": "Page", "title": "Aastha Homepage", "meta": "Start here", "url": "/"},
        "/conditions/": {"badge": "Directory", "title": "Patient Concerns (8 areas)", "meta": "Browse by what you notice", "url": "/conditions/"},
        "/treatments/": {"badge": "Directory", "title": "All 52 Treatment Guides", "meta": "Medical, laser, hair & aesthetic care", "url": "/treatments/"},
        "/dr-cheena-langer/": {"badge": "Doctor", "title": "Dr. Cheena Langer", "meta": "MD Dermatology, Venereology & Leprology", "url": "/dr-cheena-langer/"},
        "/locations/": {"badge": "Clinics", "title": "Jammu Clinics & Timings", "meta": "Compare Karan Nagar & Paloura", "url": "/locations/"},
        "/book-appointment/": {"badge": "Booking", "title": "Request a Consultation", "meta": "Prepare a WhatsApp request for reception", "url": "/book-appointment/"},
        "/blog/": {"badge": "Journal", "title": "The Skin Journal", "meta": "Patient education articles", "url": "/blog/"},
        "/contact/": {"badge": "Contact", "title": "Contact Reception", "meta": "Phone & clinic details", "url": "/contact/"},
    }
    for t in cms.get("treatments", []):
        url_map[t["url"]] = {"badge": "Guide", "title": t["shortTitle"], "meta": t.get("summary", "")[:140], "url": t["url"]}
    for c in cms.get("concerns", []):
        url_map[c["url"]] = {"badge": "Concern", "title": c["title"], "meta": c.get("summary", "")[:140], "url": c["url"]}
    for j in cms.get("journal", []):
        url_map[j["url"]] = {"badge": "Journal", "title": j["title"], "meta": j.get("summary", "")[:140], "url": j["url"]}
    for cl in cms.get("clinics", []):
        url_map[cl["url"]] = {"badge": "Clinic", "title": cl["name"], "meta": cl.get("address", "")[:140], "url": cl["url"]}
    return url_map


def _validate_action(raw_action: Any, valid_urls: set[str], user_query: str = "") -> dict[str, Any] | None:
    """Strictly validates any LLM-proposed action server-side; rejects unknown actions or unverified URLs."""
    if not isinstance(raw_action, dict):
        return None
    atype = str(raw_action.get("type") or "").strip()
    if atype == "navigate":
        url = str(raw_action.get("url") or "").strip()
        if url in valid_urls or url in ALLOWED_STATIC_PATHS:
            return {"type": "navigate", "url": url}
        return None
    if atype == "scroll":
        direction = str(raw_action.get("direction") or "")
        if direction in {"down", "up", "top"}:
            return {"type": "scroll", "direction": direction}
        return None
    if atype == "motion":
        mode = str(raw_action.get("mode") or "")
        if mode in {"pause", "resume"}:
            return {"type": "motion", "mode": mode}
        return None
    if atype == "textSize":
        mode = str(raw_action.get("mode") or "")
        if mode in {"bigger", "smaller", "reset"}:
            return {"type": "textSize", "mode": mode}
        return None
    if atype == "copyLink":
        url = str(raw_action.get("url") or "").strip()
        if url in valid_urls or url in ALLOWED_STATIC_PATHS:
            return {"type": "copyLink", "url": url}
        return None
    if atype == "openDirections":
        if not re.search(r"\b(directions?|maps?|route|navigate|rasta|wath|kiyan\s+jana)\b|रास्ता|मैप|दिशा|कियां\s*जाणा|وَتھ", user_query or "", re.I):
            return None
        branch = str(raw_action.get("branch") or "").strip().lower()
        if branch in {"karan-nagar", "paloura"}:
            return {"type": "openDirections", "branch": branch}
        return None
    if atype == "switchLanguage":
        target = str(raw_action.get("lang") or "").strip()
        if target in {"en-IN", "hi-IN", "doi-IN", "ks-IN"}:
            return {"type": "switchLanguage", "lang": target}
        return None
    if atype == "openSection":
        anchor = str(raw_action.get("anchor") or "").strip().lstrip("#")
        if re.fullmatch(r"[a-z0-9][a-z0-9\-]{0,64}", anchor, re.I):
            return {"type": "openSection", "anchor": anchor}
        return None
    if atype == "searchSite":
        q = re.sub(r"[<>\"'`]", "", str(raw_action.get("query") or "")).strip()[:80]
        if len(q) >= 2:
            return {"type": "searchSite", "query": q}
        return None
    if atype in {"readSection", "stopSpeaking", "closeAssistant", "historyBack", "compareClinics", "folioHelp"}:
        return {"type": atype}
    return None


def _parse_model_json(raw_text: str) -> dict[str, Any]:
    text = str(raw_text or "").strip()
    if not text:
        return {}
    # Strip optional markdown code fences
    fence = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, flags=re.S)
    if fence:
        text = fence.group(1)
    elif "{" in text and "}" in text:
        text = text[text.find("{") : text.rfind("}") + 1]
    try:
        parsed = json.loads(text)
        if isinstance(parsed, dict) and parsed.get("reply"):
            return parsed
    except json.JSONDecodeError:
        pass
    # Graceful plain-text fallback if model replied conversationally or with markdown fields instead of JSON
    fallback = str(raw_text).strip()
    md_reply = re.search(r"\*\*Reply:\*\*\s*\"([^\"]+)\"", fallback, flags=re.I)
    if md_reply:
        fallback = md_reply.group(1).strip()
    else:
        # Strip any leaked markdown schema lines (<br>**Mood:** ..., **cardUrls:** ..., etc.)
        fallback = re.split(r"(?:<br\s*/?>|\n)\s*\*\*(?:Mood|Reply|cardUrls|suggestBooking|action)\s*:\*\*", fallback, maxsplit=1, flags=re.I)[0]
        fallback = re.sub(r"<br\s*/?>", " ", fallback, flags=re.I)
        fallback = re.sub(r"\*\*(?:Mood|Reply|cardUrls|suggestBooking|action)\s*:\*\*.*", "", fallback, flags=re.I | re.S)
    return {"reply": fallback.strip()[:700], "mood": "happy", "cardUrls": [], "action": None}


# ---------------------------------------------------------------------------
# Django HTTP Endpoints (strictly gated behind derma_dew_enabled)
# ---------------------------------------------------------------------------

def _session_key(request) -> str:
    ip = request.META.get("HTTP_X_FORWARDED_FOR", "").split(",")[0].strip() or request.META.get("REMOTE_ADDR", "local")
    sid = request.headers.get("X-Dew-Session", "")[:32]
    return f"{ip}:{sid}"


def serve_derma_dew_health(request):
    """Health, provider configuration & ₹0 budget telemetry (never exposes secrets)."""
    if not derma_dew_enabled(request):
        raise Http404

    load_local_dew_env()
    cf = CloudflareWorkersAIProvider()
    groq = GroqFreeProvider()
    or_prov = OpenRouterFreeProvider()
    active = get_active_provider()

    payload = {
        "status": "ok",
        "activeProvider": active.name if active else "deterministic-cms-only",
        "activeModel": active.model_id() if active else None,
        "hostedConfigured": active is not None,
        "providers": {
            "cloudflare": {
                "configured": cf.is_configured(),
                "model": cf.model_id(),
                "freeTier": "10,000 Neurons/day (Workers Free hard cap, ZDR, no training)",
            },
            "groq": {
                "configured": groq.is_configured(),
                "model": groq.model_id(),
                "optInRequired": "DEW_ENABLE_GROQ=1 + GROQ_API_KEY",
            },
            "openrouter": {
                "configured": or_prov.is_configured(),
                "model": or_prov.model_id(),
                "optInRequired": "DEW_ENABLE_OPENROUTER=1 + DEW_OPENROUTER_PRIVACY_APPROVED=1 + OPENROUTER_API_KEY (:free + ZDR enforced)",
            },
            "ollama": {
                "configured": False,
                "status": "deferred_optional_future_backup",
            },
            "deterministicCms": {
                "configured": True,
                "status": "unconditional_fallback",
            },
        },
        "budget": BUDGET_GUARD.snapshot(),
    }
    resp = JsonResponse(payload)
    resp["Cache-Control"] = "no-store"
    resp["X-Robots-Tag"] = "noindex, nofollow"
    return resp


@csrf_exempt
def serve_derma_dew_chat(request):
    """Server-side AI chat endpoint with privacy firewall, ₹0 budgets & unconditional CMS fallback."""
    if not derma_dew_enabled(request):
        raise Http404
    if request.method != "POST":
        return JsonResponse({"error": "method_not_allowed"}, status=405)

    # Same-origin guard (prevents cross-site abuse of free quota)
    origin = request.headers.get("Origin", "")
    host = request.get_host()
    if origin and host not in origin:
        return JsonResponse({"fallbackToLocal": True, "reason": "origin_mismatch"}, status=403)

    if request.body and len(request.body) > MAX_CHAT_BODY_BYTES:
        return JsonResponse(
            {"fallbackToLocal": True, "reason": "payload_too_large", "externalTransmitted": False},
            status=413,
        )

    try:
        body = json.loads(request.body.decode("utf-8")) if request.body else {}
    except (ValueError, UnicodeDecodeError):
        return JsonResponse({"fallbackToLocal": True, "reason": "invalid_json"}, status=400)

    lim = BUDGET_GUARD.limits()
    query = str(body.get("query") or "").strip()[: lim["max_input_chars"]]
    lang = _detect_request_lang(str(body.get("lang") or ""), query)
    page_context = body.get("context") if isinstance(body.get("context"), dict) else {}
    memory = body.get("memory") if isinstance(body.get("memory"), dict) else {}
    raw_history = body.get("history") if isinstance(body.get("history"), list) else []

    if not query:
        return JsonResponse({"fallbackToLocal": True, "reason": "empty_query"})

    # 1. Privacy & Clinical Firewall (runs BEFORE any external provider call!)
    safety = inspect_privacy_and_clinical_safety(query)
    if not safety["allow_external"]:
        resp = JsonResponse({
            "fallbackToLocal": True,
            "reason": safety["reason"],
            "privacyNotice": safety["notice"],
            "externalTransmitted": False,
            "provider": "deterministic-cms-local-guardrail",
        })
        resp["Cache-Control"] = "no-store"
        return resp

    # 2. Check configured provider
    provider = get_active_provider()
    if provider is None:
        resp = JsonResponse({
            "fallbackToLocal": True,
            "reason": "no_hosted_credentials_configured",
            "externalTransmitted": False,
            "provider": "deterministic-cms",
        })
        resp["Cache-Control"] = "no-store"
        return resp

    # 3. Enforce ₹0 daily request/token/neuron budgets & per-session rate limits
    s_key = _session_key(request)
    allowed, budget_reason = BUDGET_GUARD.check_allowed(s_key)
    if not allowed:
        resp = JsonResponse({
            "fallbackToLocal": True,
            "reason": budget_reason,
            "externalTransmitted": False,
            "provider": "deterministic-cms-budget-fallback",
            "budget": BUDGET_GUARD.snapshot(),
        })
        resp["Cache-Control"] = "no-store"
        return resp

    # 4. Ground with overhauled topic-aware, negation-safe Wagtail RAG & Education Library
    cms = build_derma_dew_payload(request)
    rag = retrieve_grounded_knowledge(query, cms, memory=memory)
    system_prompt = _build_system_prompt(cms, rag, lang, page_context, memory=memory)

    messages: list[dict[str, str]] = [{"role": "system", "content": system_prompt}]
    for turn in raw_history[-6:]:
        if not isinstance(turn, dict):
            continue
        role = "assistant" if turn.get("role") == "dew" else "user"
        txt = str(turn.get("text") or "").strip()[:300]
        if txt and inspect_privacy_and_clinical_safety(txt)["allow_external"]:
            messages.append({"role": role, "content": txt})
    messages.append({"role": "user", "content": query})

    # 5. Bounded retry + timeout call to hosted provider
    timeout_s = float(os.environ.get("DEW_TIMEOUT_SECONDS", "9.0"))
    result = None
    last_err = ""
    for attempt in range(2):
        try:
            result = provider.chat(messages, timeout_s=timeout_s)
            if result and result.get("content"):
                break
        except urllib.error.HTTPError as exc:
            last_err = f"http_{exc.code}"
            if exc.code in {401, 403, 429}:
                break  # Do not retry auth or quota exhaustion
            time.sleep(0.35)
        except Exception as exc:
            last_err = type(exc).__name__
            time.sleep(0.35)

    if not result or not result.get("content"):
        resp = JsonResponse({
            "fallbackToLocal": True,
            "reason": f"provider_error:{last_err or 'empty_response'}",
            "externalTransmitted": False,
            "provider": "deterministic-cms-error-fallback",
        })
        resp["Cache-Control"] = "no-store"
        return resp

    # 6. Record ₹0 budget consumption & validate structured output server-side
    BUDGET_GUARD.record_usage(
        session_key=s_key,
        provider_name=provider.name,
        prompt_tokens=result.get("prompt_tokens", 0),
        completion_tokens=result.get("completion_tokens", 0),
        neurons=result.get("neurons", 0.0),
    )

    parsed = _parse_model_json(result["content"])
    raw_reply = str(parsed.get("reply") or "").strip()
    # Prevent rare LLM repetition loops on Perso-Arabic / Indic combining diacritics
    raw_reply = re.sub(r"([\u064B-\u065F\u0670\u06D6-\u06ED\u0900-\u0903\u093A-\u094F])\1{2,}", r"\1", raw_reply)
    raw_reply = re.sub(r"([^\w\s])\1{5,}", r"\1", raw_reply)
    if lang == "doi-IN":
        # Prevent accidental Punjabi pronoun/postposition slips from general LLMs when replying in Dogri
        _dogri_fixes = (
            (re.compile(r"\btuss?i\b", re.I), "tus"),
            (re.compile(r"\btuha+de\b", re.I), "tunde"),
            (re.compile(r"\btuha+da\b", re.I), "tunda"),
            (re.compile(r"\btuha+di\b", re.I), "tundi"),
            (re.compile(r"\bsa+dda\b", re.I), "asda"),
            (re.compile(r"\bsa+ddi\b", re.I), "asdi"),
            (re.compile(r"\bvich\b", re.I), "ch"),
            (re.compile(r"\bhaig[ai]\b", re.I), "ae"),
            (re.compile(r"\bhaige\b", re.I), "ne"),
            (re.compile(r"तुसीं"), "तुस"),
            (re.compile(r"तुहाडे"), "तुंदे"),
            (re.compile(r"तुहाडा"), "तुंदा"),
            (re.compile(r"तुहाडी"), "तुंदी"),
            (re.compile(r"साड्डा"), "असदा"),
            (re.compile(r"विच"), "च"),
        )
        for _pat, _rep in _dogri_fixes:
            def _case_repl(m, r=_rep):
                tok = m.group(0)
                if tok[:1].isupper() and r[:1].isascii():
                    return r[:1].upper() + r[1:]
                return r
            raw_reply = _pat.sub(_case_repl, raw_reply)
    reply_text = _strip_secret_leaks(raw_reply).strip()
    # Strict URL & Domain Firewall (Phase 10.1C):
    # External LLMs must NEVER emit unverified/hallucinated domains (e.g. aasthaskincentre.com).
    # Allow ONLY official www.aasthaskincentre.in, wa.me/917006613362, or verified internal paths!
    def _clean_domain_match(m):
        found = m.group(0)
        low = found.lower()
        if "aasthaskincentre.in" in low or "wa.me/917006613362" in low:
            return found
        if any(k in low for k in ("book", "appoint", "slot", "consult")):
            return "/book-appointment/"
        if "paloura" in low:
            return "/locations/paloura/"
        if "karan" in low or "amphalla" in low:
            return "/locations/karan-nagar/"
        return "www.aasthaskincentre.in"

    reply_text = re.sub(
        r"(?:https?://|www\.)[^\s),;\"'<>]+|\b[a-z0-9][a-z0-9\-]{2,}\.(?:com|in|org|net|co\.in|io|clinic|health)(?:/[^\s),;\"'<>]*)?",
        _clean_domain_match,
        reply_text,
        flags=re.I,
    )
    # 5b. Guard against false forwarding claims or arbitrary brand endorsements from external LLM
    if re.search(r"\b(i(?:'ll| will| can| have|'ve)\s+(?:forward|pass\s+on|send|relay|share)\s+(?:your\s+)?(?:concerns?|details?|notes?|medical\s+history|summary|message)\s+(?:directly\s+)?to\s+dr\.?)", reply_text, re.I):
        reply_text = re.sub(
            r"[^.!?]*\b(?:forward|pass\s+on|send|relay|share)\s+(?:your\s+)?(?:concerns?|details?|notes?|medical\s+history|summary|message)\s+(?:directly\s+)?to\s+dr\.?[^.!?]*[.!?]?",
            "I cannot forward notes directly on my own — you can review and approve a consultation summary inside the appointment request card, or share clinical details privately in person with Dr. Cheena Langer.",
            reply_text,
            flags=re.I,
        ).strip()
    if not reply_text:
        return JsonResponse({"fallbackToLocal": True, "reason": "empty_parsed_reply"})

    mood = str(parsed.get("mood") or "happy").strip()
    if mood not in ALLOWED_MOODS:
        mood = "happy"

    url_map = _allowed_url_map(cms)
    raw_urls = parsed.get("cardUrls") if isinstance(parsed.get("cardUrls"), list) else []
    cards = []
    seen_urls: set[str] = set()
    for u in raw_urls[:4]:
        if isinstance(u, str) and u in url_map and u not in seen_urls:
            seen_urls.add(u)
            cards.append(url_map[u])

    validated_action = _validate_action(parsed.get("action"), set(url_map.keys()), query)

    # 7. Dedicated Final Response Validation Gate (Phase 10.1D):
    #    Validates repeated questions, irrelevant/negated cards, unsupported claims, unverified domains,
    #    brand endorsements, false forwarding/confirmation promises, and unsafe clinical guidance.
    validated = validate_final_response(
        reply_text=reply_text,
        cards=cards,
        action=validated_action,
        rag_context=rag,
        memory=memory,
        cms=cms,
        user_query=query,
    )

    resp = JsonResponse({
        "fallbackToLocal": False,
        "provider": provider.name,
        "model": result.get("model", provider.model_id()),
        "externalTransmitted": True,
        "reply": validated["reply"],
        "mood": mood,
        "lang": lang,
        "cards": validated["cards"],
        "suggestBooking": bool(parsed.get("suggestBooking", False)),
        "action": validated["action"],
        "ragMeta": {
            "activeTopic": rag.get("activeTopic") or "",
            "inheritedFromMemory": bool(rag.get("inheritedFromMemory")),
            "excludedTopics": rag.get("excludedTopics") or [],
            "patientFacts": rag.get("mergedFacts") or {},
            "abstained": bool(rag.get("abstained")),
        },
        "validationFlags": validated["validationFlags"],
        "usage": {
            "promptTokens": result.get("prompt_tokens", 0),
            "completionTokens": result.get("completion_tokens", 0),
            "estimatedNeurons": round(float(result.get("neurons", 0.0)), 4),
        },
        "budget": BUDGET_GUARD.snapshot(),
    })
    resp["Cache-Control"] = "no-store"
    resp["X-Robots-Tag"] = "noindex, nofollow"
    return resp
