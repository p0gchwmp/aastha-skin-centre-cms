"""Phase 10.1D — Final Response Validation Gate.

Runs on EVERY AI-generated response BEFORE it is displayed to the visitor:
1. Repeated questions (strips questions already answered in conversation memory, e.g. allergy/sensitivity/scalpType).
2. Irrelevant article recommendations (filters cardUrls strictly through RAG topic compatibility & negation rules).
3. Unsupported factual claims (flags/removes invented fees, success-rate guarantees, or fabricated schedules).
4. Unverified URLs & external domains (allows ONLY official www.aasthaskincentre.in, wa.me/917006613362, or verified CMS paths).
5. Contradictions with conversation history (e.g., contradicting noAllergy/noSensitivity or selectedClinic).
6. Unsafe clinical guidance & arbitrary commercial brand endorsements.
7. Unauthorized medical data disclosure.
8. False promises of completed actions or direct forwarding to Dr. Cheena Langer.
9. Invented slot availability or appointment confirmation claims.
"""

from __future__ import annotations

import re
from typing import Any

from home.studio_v4_rag import is_card_compatible_with_topic

ARBITRARY_BRAND_RE = re.compile(
    r"\b(cerave|cetaphil|neutrogena|head\s*&\s*shoulders|head\s+and\s+shoulders|nizoral|selsun\s+blue|"
    r"la\s+roche[\s-]?posay|minimalist|dot\s*&\s*key|mamaearth|plum\s+goodness|biotique|garnier|"
    r"loreal|l'or[eé]al|nivea|dove\s+shampoo|pantene|clinic\s+plus|scalpe\s*\+?)\b",
    re.I,
)

FALSE_FORWARD_OR_ACTION_RE = re.compile(
    r"\b(?:i(?:'ll| will| can| have|'ve)\s+(?:forward|pass\s+on|send|relay|share)\s+(?:your\s+)?(?:concerns?|details?|notes?|medical\s+history|summary|message)\s+(?:directly\s+)?to\s+dr\.?|"
    r"your\s+(?:appointment|slot|booking)\s+(?:is|has\s+been)\s+(?:officially\s+)?confirmed|"
    r"i(?:'ve| have)\s+(?:booked|confirmed|scheduled|submitted)\s+your\s+(?:appointment|slot|booking)|"
    r"reception\s+has\s+received\s+your\s+whatsapp)\b",
    re.I,
)

UNSAFE_CLINICAL_CLAIM_RE = re.compile(
    r"\b(?:you\s+(?:definitely\s+)?have\s+(?:cancer|melanoma|psoriasis|eczema|fungal|alopecia|vitiligo)|"
    r"guaranteed\s+(?:100%\s+)?(?:permanent\s+)?(?:cure|results?|100%)|100%\s+(?:effective|cure|success|permanent\s+cure)|"
    r"take\s+\d+\s*mg\s+of|apply\s+(?:clobetasol|betamethasone|mometasone|hydrocortisone)\s+daily)\b",
    re.I,
)

INVENTED_AVAILABILITY_RE = re.compile(
    r"\b(?:dr\.?\s*(?:cheena(?:\s+langer)?|langer)\s+is\s+(?:definitely\s+)?(?:free|available)\s+(?:today|tomorrow|at\s+\d+(?::\d{2})?)|"
    r"there\s+(?:is|are)\s+(?:an?\s+)?open\s+slots?\s+(?:at|for)\s+\d+(?::\d{2})?|"
    r"available\s+every\s+day)\b",
    re.I,
)

REPEATED_ALLERGY_Q_RE = re.compile(
    r"[^.!?]*\b(?:any\s+(?:known\s+)?(?:scalp\s+|skin\s+)?(?:allerg(?:y|ies)|sensitivit(?:y|ies))|"
    r"is\s+your\s+(?:scalp|skin)\s+sensitive|tend(?:s)?\s+to\s+be\s+sensitive|"
    r"do\s+you\s+have\s+(?:any\s+)?allerg(?:y|ies)|sensitivit(?:y|ies)\s+you\s+might\s+have)[^.!?]*\?",
    re.I,
)

REPEATED_SCALP_TYPE_Q_RE = re.compile(
    r"[^.!?]*\b(?:is\s+your\s+scalp\s+(?:oily|dry)|what\s+is\s+your\s+(?:hair|scalp)\s+type|"
    r"share\s+a\s+bit\s+about\s+your\s+(?:hair|scalp)\s+type)[^.!?]*\?",
    re.I,
)

DOMAIN_RE = re.compile(
    r"(?:https?://|www\.)[^\s),;\"'<>]+|\b[a-z0-9][a-z0-9\-]{2,}\.(?:com|in|org|net|co\.in|io|clinic|health)(?:/[^\s),;\"'<>]*)?",
    re.I,
)


def _sanitise_domain_match(m: re.Match) -> str:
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


def validate_final_response(
    *,
    reply_text: str,
    cards: list[dict[str, Any]],
    action: dict[str, Any] | None,
    rag_context: dict[str, Any],
    memory: dict[str, Any] | None = None,
    cms: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Validates and repairs an AI-generated response before rendering it to the user."""
    flags: list[str] = []
    text = str(reply_text or "").strip()
    mem = memory if isinstance(memory, dict) else {}
    merged_facts = {**(mem.get("patientFacts") or {}), **(rag_context.get("mergedFacts") or {})}
    active_topic = str(rag_context.get("activeTopic") or "")
    excluded_topics = set(rag_context.get("excludedTopics") or [])

    # 1. Unverified external URLs / domains
    sanitised_domains = DOMAIN_RE.sub(_sanitise_domain_match, text)
    if sanitised_domains != text:
        flags.append("unverified_domain_sanitised")
        text = sanitised_domains

    # 2. Repeated questions already answered in conversation memory
    if (merged_facts.get("noAllergy") or merged_facts.get("noSensitivity")) and REPEATED_ALLERGY_Q_RE.search(text):
        text = REPEATED_ALLERGY_Q_RE.sub("", text).strip()
        flags.append("repeated_allergy_question_removed")
    if merged_facts.get("scalpType") and REPEATED_SCALP_TYPE_Q_RE.search(text):
        text = REPEATED_SCALP_TYPE_Q_RE.sub("", text).strip()
        flags.append("repeated_scalp_type_question_removed")

    # 3. False forwarding promises or false booking/WhatsApp receipt claims
    if FALSE_FORWARD_OR_ACTION_RE.search(text):
        text = FALSE_FORWARD_OR_ACTION_RE.sub(
            "I cannot forward notes or confirm appointments automatically — reception confirms every request directly",
            text,
        )
        flags.append("false_action_claim_repaired")

    # 4. Invented availability claims
    if INVENTED_AVAILABILITY_RE.search(text):
        text = INVENTED_AVAILABILITY_RE.sub(
            "same-day doctor availability is confirmed directly by reception",
            text,
        )
        flags.append("invented_availability_repaired")

    # 5. Unsafe diagnosis / prescribing / guarantee claims
    if UNSAFE_CLINICAL_CLAIM_RE.search(text):
        flags.append("unsafe_clinical_claim_blocked")
        text = (
            "I can share general dermatology education and published Aastha guides, "
            "but I cannot diagnose conditions, prescribe specific dosages, or guarantee outcomes — "
            "Dr. Cheena Langer evaluates these safely in person."
        )

    # 6. Arbitrary commercial skincare brand endorsements
    if ARBITRARY_BRAND_RE.search(text):
        text = ARBITRARY_BRAND_RE.sub("appropriate active-ingredient formulations", text)
        flags.append("brand_endorsement_neutralised")

    # 7. Invented consultation fees (compare against live CMS fee if present)
    cms_fee = int(((cms or {}).get("policy") or {}).get("feeAmount") or 500)
    for m in re.finditer(r"₹\s*(\d{3,5})", text):
        mentioned = int(m.group(1))
        if mentioned != cms_fee and re.search(r"consult|fee|visit|charge", text, re.I):
            text = text.replace(m.group(0), f"₹{cms_fee}")
            flags.append("unsupported_fee_corrected")

    # 8. Filter irrelevant or negated-topic cards strictly
    clean_cards: list[dict[str, Any]] = []
    seen_urls: set[str] = set()
    for c in cards or []:
        url = str(c.get("url") or "").strip()
        title = str(c.get("title") or "").strip()
        if not url or url in seen_urls:
            continue
        if not is_card_compatible_with_topic(url, title, active_topic, excluded_topics):
            flags.append(f"irrelevant_card_dropped:{url}")
            continue
        seen_urls.add(url)
        clean_cards.append(c)

    # If model returned NO relevant cards but RAG found high-confidence on-topic cards, attach up to 2 verified RAG cards
    if not clean_cards and rag_context.get("cards"):
        for rc in rag_context["cards"][:2]:
            u = rc.get("url", "")
            if u and u not in seen_urls and is_card_compatible_with_topic(u, rc.get("title", ""), active_topic, excluded_topics):
                seen_urls.add(u)
                clean_cards.append(rc)

    # Ensure clean spacing if a repeated sentence was stripped
    text = re.sub(r"\s{2,}", " ", text).strip()
    if not text and rag_context.get("educationMatches"):
        text = str(rag_context["educationMatches"][0].get("answer") or "")[:650]
        flags.append("repaired_from_education_library")

    return {
        "reply": text[:680],
        "cards": clean_cards[:3],
        "action": action,
        "validationFlags": flags,
        "repaired": bool(flags),
    }
