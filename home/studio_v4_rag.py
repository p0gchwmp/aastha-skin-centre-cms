"""Phase 10.1D — Overhauled Context-Aware RAG, Topic Classification & Negation Engine.

Fixes systemic retrieval defects exposed in owner QA:
- Classifies queries into canonical clinical & clinic-admin topics.
- Parses negations & contradictions ("no allergy", "not sensitive", "no acne") so negated terms
  are NEVER matched positively and negated topics are explicitly excluded.
- Reformulates follow-up turns ("Can you recommend me one?", "Oily scalp", "No allergy or sensitivity")
  using structured multi-turn conversation memory so the active clinical topic is preserved.
- Enforces strict topic-compatibility gates, IDF-weighted scoring, minimum relevance thresholds,
  duplicate suppression, and clean abstention (0 cards rather than irrelevant filler cards).
"""

from __future__ import annotations

import re
from typing import Any

# Stop words excluded from keyword matching so generic filler never triggers false hits
STOP_WORDS = frozenset({
    "the", "and", "for", "with", "about", "what", "where", "when", "how", "can", "you", "your",
    "this", "that", "from", "have", "want", "need", "please", "tell", "show", "find", "help",
    "info", "does", "there", "here", "into", "some", "any", "all", "are", "get", "see", "look",
    "would", "like", "know", "read", "guide", "page", "much", "which", "recommend", "recommendation",
    "suggest", "suggestion", "best", "good", "one", "use", "using", "try", "tried", "should",
    "could", "more", "very", "just", "also", "really", "actually", "skin", "care", "treatment",
    "treatments", "issue", "problem", "concern", "doctor", "aastha", "jammu", "centre", "center",
    "clinic", "hai", "kya", "mein", "karo", "batao", "chahiye", "chaidi", "hegi", "chhu", "chhi",
})

# ---------------------------------------------------------------------------
# Canonical Topic Taxonomy (with multilingual & regional synonyms)
# ---------------------------------------------------------------------------

TOPIC_DEFINITIONS: dict[str, dict[str, Any]] = {
    "dandruff_scalp": {
        "label": "Dandruff & Scalp Care",
        "patterns": re.compile(
            r"\b(dandruff|seborrh(?:oe|e)ic\s+dermatitis|flaky\s+scalp|scalp\s+flakes?|white\s+flak(?:es?|ing)|"
            r"flaking\s+on\s+my\s+(?:oily\s+)?(?:scalp|crown|hairline)|flaky\s+patch\s+near\s+my\s+hairline|"
            r"oily\s+(?:scalp|crown)|itchy\s+scalp|dry\s+scalp|scalp\s+buildup|antifungal\s+scalp\s+wash|"
            r"anti[\s-]?dandruff|dandruff\s+shampoo|medicated\s+shampoo|shampoo.*(?:scalp|flak|dandruff)|"
            r"ketoconazole|ciclopirox|zinc\s+pyrithione|selenium\s+sulfide|piroctone\s+olamine|coal\s+tar|nizoral|"
            r"rusi|roosi|khushki|sir\s+mein\s+rusi|baalon\s+mein\s+rusi)\b|रूसी|डैंड्रफ|सिर\s*की\s*खुजली",
            re.I,
        ),
        "allowed_slugs": ("dandruff", "seborrheic-dermatitis", "scalp", "hair-scalp"),
        "blocked_slugs": (
            "acne", "scar", "acanthosis", "black-neck", "skin-cancer", "cancer", "melasma",
            "vitiligo", "keloid", "dpn", "seborrheic-keratosis", "keratosis", "botulinum",
            "hifu", "cryolipolysis", "tattoo", "ingrown", "wart", "mole", "skin-allergy", "child",
        ),
        "synonyms": ["dandruff", "seborrheic dermatitis", "scalp", "ketoconazole", "zinc pyrithione"],
    },
    "hair_fall": {
        "label": "Hair Fall & Alopecia",
        "patterns": re.compile(
            r"\b(hair\s*fall|hair\s*loss|alopecia|balding|thinning\s+hair|hair\s+thinning|hair\s+shedding|"
            r"normal\s+shedding|sudden\s+hair\s+fall|widening\s+of\s+hair\s+part|more\s+hair\s+than\s+usual|"
            r"hair\s+brush.*hair|hair\s+transplant|prp\s+hair|gfc\s+hair|minoxidil|hair\s+health\s+tips|"
            r"baal\s+(?:bade\s+|bahut\s+)?(?:jhad|gir)\w*|ganjapan|wal\s*tshun|mas\s*tshun)\b|"
            r"बाल\s*झड़|बालों\s*का\s*झड़ना|वाल\s*झड़|وال\s*ژھُن|ماس\s*ژھُن",
            re.I,
        ),
        "allowed_slugs": ("hair-fall", "hair-loss", "alopecia", "prp", "gfc", "hair-transplant", "hair-scalp"),
        "blocked_slugs": ("acne", "acanthosis", "skin-cancer", "melasma", "vitiligo", "laser-hair", "wart", "nail", "skin-allergy", "dandruff"),
        "synonyms": ["hair fall", "alopecia", "prp", "gfc", "hair transplant"],
    },
    "acne_scars": {
        "label": "Acne, Pimples & Acne Scars",
        "patterns": re.compile(
            r"\b(acne|pimples?|zits?|breakouts?|blackheads?|whiteheads?|comedones?|cystic\s+acne|"
            r"small\s+bumps.*forehead|deep\s+pits.*cheeks|indented\s+marks.*breakouts|"
            r"acne\s+scars?|post[\s-]?acne|acne\s+marks?|pitted\s+scars?|mnrf|muhase|muhanse|daane|phunsi|buthas\s+daane)\b|"
            r"मुंहासे|पिंपल्स|दाने|मुंहासों\s*के\s*दाग|دانہ",
            re.I,
        ),
        "allowed_slugs": ("acne", "scar", "mnrf", "co2", "peel", "oily-skin"),
        "blocked_slugs": ("dandruff", "skin-cancer", "vitiligo", "hair-transplant", "ingrown", "cryolipolysis", "skin-allergy"),
        "synonyms": ["acne", "pimples", "acne scars", "post-acne", "salicylic"],
    },
    "oily_dry_skin": {
        "label": "Oily, Dry & Combination Skin Care",
        "patterns": re.compile(
            r"\b(oily\s+skin|dry\s+(?:flaky\s+)?(?:facial\s+)?skin|combination\s+skin|dehydrated\s+skin|"
            r"flaky\s+(?:facial\s+)?skin|winter\s+flaking\s+face|skin\s+barrier|tight\s+and\s+rough|"
            r"face\s+gets\s+shiny|face\s+wash|syndet\s+cleanser|cleanser|excess\s+oil|sebum|greasy\s+face|"
            r"rough\s+skin|chapped\s+skin|petroleum\s+jelly.*dry|urea.*ceramides|non[\s-]?comedogenic\s+gel\s+moisturi[sz]\w*)\b|रूखी\s*त्वचा|तैलीय\s*त्वचा",
            re.I,
        ),
        "allowed_slugs": ("oily-skin", "dry-skin", "eczema", "acne", "moistur", "barrier", "skincare"),
        "blocked_slugs": ("skin-cancer", "acanthosis", "hair-transplant", "wart", "ingrown", "cryolipolysis", "dandruff"),
        "synonyms": ["oily skin", "dry skin", "cleanser", "moisturizer", "ceramides", "skin barrier"],
    },
    "sunscreen_moisturizer": {
        "label": "Sunscreen & Moisturiser Education",
        "patterns": re.compile(
            r"\b(sunscreens?|sunblocks?|spf\s*\d*|pa\+{1,4}|uv\s*(?:rays?|protection)|sun\s+protection|"
            r"moisturis\w*|moisturiz\w*|hydrating\s+cream|hydrate\s+dry\s+skin|ceramides?|hyaluronic\s+acid|"
            r"glycerin.*dry|zinc\s+oxide|titanium\s+dioxide|broad[\s-]?spectrum)\b|सनस्क्रीन|मॉइस्चराइजर",
            re.I,
        ),
        "allowed_slugs": ("sun", "melasma", "pigment", "oily-skin", "eczema", "skincare", "moistur"),
        "blocked_slugs": ("skin-cancer", "acanthosis", "hair-transplant", "wart", "ingrown", "dandruff", "cryolipolysis"),
        "synonyms": ["sunscreen", "spf", "moisturizer", "ceramides", "sun protection"],
    },
    "pigmentation_melasma": {
        "label": "Pigmentation, Melasma & Uneven Tone",
        "patterns": re.compile(
            r"\b(melasma|melazma|pigmentation|hyperpigmentation|dark\s+spots?|dark\s+circles?|dark\s+lips?|"
            r"lips\s+have\s+become\s+noticeably\s+darker|brown(?:ish)?\s+(?:butterfly\s+)?patches?(?:\s+(?:across|on)\s+(?:my\s+)?(?:nose|cheeks?|cheekbones?))?|"
            r"darkening\s+around.*neck|black\s+neck|acanthosis|freckles?|tanning|sun\s+damage|uneven\s+(?:skin\s+)?tone|"
            r"kojic\s+acid|alpha\s+arbutin|jhaiya|jhaiyan|chhaiya|dhabbe|kalapan)\b|"
            r"झाइयां|पिगमेंटेशन|काले\s*धब्बे|میلاسما",
            re.I,
        ),
        "allowed_slugs": ("melasma", "pigment", "freckle", "sun-damage", "dark-circle", "dark-lip", "black-neck", "acanthosis", "peel", "q-switched"),
        "blocked_slugs": ("dandruff", "hair-transplant", "ingrown", "wart", "skin-cancer", "skin-allergy"),
        "synonyms": ["melasma", "pigmentation", "dark spots", "sunscreen", "azelaic"],
    },
    "itching_allergy_eczema": {
        "label": "Itching, Allergy, Eczema & Rashes",
        "patterns": re.compile(
            r"\b(eczema|atopic\s+dermatitis|contact\s+dermatitis|skin\s+allergy|allergic\s+rash|hives|urticaria|"
            r"red\s+welts|itching|itchy\s+skin|purple\s+itchy\s+flat\s+bumps|flushing\s+on\s+cheeks|"
            r"rash|rashes|redness|rosacea|lichen\s+planus|khujli|khurak|kharish)\b|"
            r"खुजली|खुरक|एलर्जी|एक्जिमा|خارش",
            re.I,
        ),
        "allowed_slugs": ("allergy", "eczema", "urticaria", "itching", "rosacea", "lichen", "rash"),
        "blocked_slugs": ("dandruff", "hair-transplant", "acanthosis", "skin-cancer", "botulinum", "hifu", "tattoo"),
        "synonyms": ["eczema", "allergy", "itching", "urticaria", "dermatitis"],
    },
    "fungal_infections": {
        "label": "Fungal & Common Skin Infections",
        "patterns": re.compile(
            r"\b(fungal|ringworm|tinea|jock\s+itch|athlete'?s?\s+foot|scabies|molluscum|boil|abscess|"
            r"circular\s+itchy\s+patch|scaly\s+circular\s+patch|itching\s+between\s+fingers.*night|"
            r"daad|dad\b|fungal\s+infection|skin\s+infection)\b|दाद|फंगल\s*इंफेक्शन|داد",
            re.I,
        ),
        "allowed_slugs": ("fungal", "ringworm", "tinea", "scabies", "molluscum", "abscess", "infection"),
        "blocked_slugs": ("dandruff", "acne", "melasma", "hair-transplant", "botulinum", "skin-cancer", "acanthosis"),
        "synonyms": ["fungal infection", "ringworm", "tinea", "scabies", "molluscum"],
    },
    "psoriasis_vitiligo": {
        "label": "Psoriasis & Vitiligo",
        "patterns": re.compile(
            r"\b(psoriasis|vitiligo|leukoderma|safed\s+daag|(?:pale\s+|chalk[\s-])?white\s+(?:patch(?:es)?|spots?)|"
            r"depigmented|silvery\s+(?:thick\s+)?scales?|red\s+scaly\s+plaques?)\b|सफेद\s*दाग|सोरायसिस",
            re.I,
        ),
        "allowed_slugs": ("psoriasis", "vitiligo"),
        "blocked_slugs": ("dandruff", "acne", "skin-cancer", "botulinum", "tattoo"),
        "synonyms": ["psoriasis", "vitiligo", "phototherapy"],
    },
    "laser_aesthetic": {
        "label": "Laser, Aesthetic & Rejuvenation Care",
        "patterns": re.compile(
            r"\b(laser\s+hair|lazr\s+hair|unwanted\s+(?:facial\s+|coarse\s+)?hair|hydrafacial|chemical\s+peel|"
            r"botox|botulinum|dermal\s+fillers?|hifu|rf\s+skin\s+tightening|cryolipolysis|"
            r"tattoo(?:\s+removal)?|old\s+ink\s+tattoo|electrolysis|ipl|q[\s-]?switched)\b|"
            r"लेजर|हाइड्राफेशियल|لیزر",
            re.I,
        ),
        "allowed_slugs": ("laser", "hydrafacial", "peel", "botulinum", "filler", "hifu", "rf-", "cryolipolysis", "tattoo", "electrolysis", "ipl", "q-switched"),
        "blocked_slugs": ("dandruff", "fungal", "skin-cancer", "skin-allergy", "child"),
        "synonyms": ["laser hair reduction", "hydrafacial", "chemical peel", "botulinum toxin", "hifu"],
    },
    "ingredients_education": {
        "label": "Skincare Ingredient Education",
        "patterns": re.compile(
            r"\b(niacinamide|salicylic\s+acid|retinol|retinoids?|adapalene|tretinoin|azelaic\s+acid|glycolic\s+acid|"
            r"lactic\s+acid|vitamin\s+c\s+serum|benzoyl\s+peroxide|aha\b|bha\b|mixing\s+many\s+acids|"
            r"patch[\s-]test.*active|peptides?|tranexamic|active\s+ingredients?|ingredients?\s+help\s+calm)\b",
            re.I,
        ),
        "allowed_slugs": ("acne", "melasma", "pigment", "oily-skin", "peel", "skincare", "dandruff"),
        "blocked_slugs": ("skin-cancer", "hair-transplant", "ingrown", "wart", "cryolipolysis", "acanthosis"),
        "synonyms": ["skincare ingredients", "salicylic acid", "niacinamide", "retinoid", "azelaic acid"],
    },
    "moles_growths_cancer": {
        "label": "Moles, Warts, Nails & Skin Checks",
        "patterns": re.compile(
            r"\b(wart|warts|mole|moles|skin\s+tags?|dpn\b|seborrheic\s+keratosis|tiny\s+dark\s+bumps\s+under\s+my\s+eyes|"
            r"cyst|lipoma|keloid|raised\s+(?:thick|firm)\s+scar|xanthelasma|yellowish.*eyelids?|"
            r"ingrown\s+toenail|painful\s+nail\s+corner|nail\s+surgery|corn\b|corns\b|painful\s+bump.*sole\s+of\s+my\s+foot|"
            r"biopsy|skin\s+cancer|changing\s+mole|massa)\b",
            re.I,
        ),
        "allowed_slugs": ("wart", "mole", "skin-tag", "dpn", "keratosis", "cyst", "lipoma", "keloid", "xanthelasma", "toenail", "nail", "corn", "biopsy", "skin-cancer"),
        "blocked_slugs": ("dandruff", "hair-transplant", "hydrafacial", "botulinum"),
        "synonyms": ["wart", "mole", "skin tag", "keloid", "ingrown toenail"],
    },
    "paediatric": {
        "label": "Children's Dermatology",
        "patterns": re.compile(
            r"\b(child|children|kid|kids|baby|infant|toddler|\d+\s+year\s+old|paediatric|pediatric|bacha|bachon|bache|shur)\b|बच्चे|شُر",
            re.I,
        ),
        "allowed_slugs": ("child", "paediatric", "pediatric", "eczema", "molluscum"),
        "blocked_slugs": ("botulinum", "hifu", "cryolipolysis", "hair-transplant", "skin-cancer", "acanthosis"),
        "synonyms": ["childrens dermatology", "paediatric", "eczema"],
    },
    "prep_aftercare_myths": {
        "label": "Treatment Preparation, Aftercare & Misconceptions",
        "patterns": re.compile(
            r"\b(aftercare|post[\s-]?treatment|before\s+(?:my\s+)?(?:laser|peel|visit|procedure|consultation|session)|"
            r"avoid\s+before\s+a\s+laser|preparation\s+before\s+my\s+first|"
            r"myth|myths|misconception|true\s+or\s+false|does\s+shaving\s+make.*thicker|"
            r"heavy\s+hair\s+oiling\s+worsen|lemon\s+safe\s+on\s+pimples|toothpaste\s+or\s+lemon|baking\s+soda\s+on\s+pimples|"
            r"warning\s+signs?\s+of\s+a\s+changing\s+mole|"
            r"when\s+should\s+i\s+(?:see|consult)\s+a\s+dermatologist)\b",
            re.I,
        ),
        "allowed_slugs": ("laser", "peel", "acne", "melasma", "book-appointment", "blog", "dandruff"),
        "blocked_slugs": ("skin-cancer", "acanthosis", "ingrown"),
        "synonyms": ["preparation", "aftercare", "misconceptions", "when to see dermatologist"],
    },
}

# ---------------------------------------------------------------------------
# Negation, Contradiction & Patient Attribute Extractor
# ---------------------------------------------------------------------------

_NEGATION_PATTERNS: tuple[tuple[re.Pattern, str, Any, str | None], ...] = (
    (re.compile(r"\b(?:no|not|without|never\s+had|don'?t\s+have|do\s+not\s+have|none)\s+(?:any\s+)?(?:known\s+)?(?:(?:[a-z]+\s+){1,3}(?:or|and)\s+)?(?:skin\s+|scalp\s+|facial\s+)?allerg(?:y|ies)\b", re.I), "noAllergy", True, "itching_allergy_eczema"),
    (re.compile(r"\b(?:no|not|without|don'?t\s+have|do\s+not\s+have)\s+(?:any\s+)?(?:known\s+)?(?:(?:[a-z]+\s+){1,3}(?:or|and)\s+)?(?:scalp\s+|skin\s+|facial\s+)?sensitiv(?:ity|ities|e)\b|\bnot\s+sensitive\b", re.I), "noSensitivity", True, "itching_allergy_eczema"),
    (re.compile(r"\bno\s+(?:known\s+)?(?:scalp\s+|skin\s+)?allerg(?:y|ies)\s+(?:or|and|/)\s+(?:scalp\s+|skin\s+)?sensitivit(?:y|ies)\b|\bno\s+(?:known\s+)?(?:scalp\s+|skin\s+)?sensitivit(?:y|ies)\s+(?:or|and|/)\s+(?:scalp\s+|skin\s+)?allerg(?:y|ies)\b", re.I), "noAllergyOrSensitivity", True, "itching_allergy_eczema"),
    (re.compile(r"\b(?:no|not|without|don'?t\s+have|do\s+not\s+have)\s+(?:any\s+)?(?:(?:[a-z]+\s+){1,3}(?:or|and)\s+)?(?:scalp\s+|skin\s+|facial\s+)?(?:itching|itch|itchiness|irritation|redness|rashes?)\b", re.I), "noItching", True, "itching_allergy_eczema"),
    (re.compile(r"\b(?:no|not|without|don'?t\s+have|do\s+not\s+have)\s+(?:any\s+)?(?:(?:[a-z]+\s+){1,3}(?:or|and)\s+)?(?:facial\s+|skin\s+)?(?:acne|pimples?|breakouts?)\b", re.I), "noAcne", True, "acne_scars"),
    (re.compile(r"\b(?:no|not|without|don'?t\s+have|do\s+not\s+have)\s+(?:any\s+)?(?:(?:[a-z]+\s+){1,3}(?:or|and)\s+)?(?:hair\s*fall|hair\s*loss|shedding)\b", re.I), "noHairFall", True, "hair_fall"),
    (re.compile(r"\b(?:no|not|without|don'?t\s+have|do\s+not\s+have)\s+(?:any\s+)?(?:(?:[a-z]+\s+){1,3}(?:or|and)\s+)?(?:scalp\s+)?(?:dandruff|flakes?|flaking)\b", re.I), "noDandruff", True, "dandruff_scalp"),
    (re.compile(r"\bnot\s+oily\b|\bno\s+oiliness\b", re.I), "notOily", True, None),
    (re.compile(r"\bnot\s+dry\b|\bno\s+dryness\b", re.I), "notDry", True, None),
)

_POSITIVE_ATTRIBUTES: tuple[tuple[re.Pattern, str, str], ...] = (
    (re.compile(r"\boily\s+scalp\b", re.I), "scalpType", "oily"),
    (re.compile(r"\bdry\s+scalp\b", re.I), "scalpType", "dry"),
    (re.compile(r"\boily\s+skin\b", re.I), "skinType", "oily"),
    (re.compile(r"\bdry\s+skin\b", re.I), "skinType", "dry"),
    (re.compile(r"\bcombination\s+skin\b", re.I), "skinType", "combination"),
    (re.compile(r"\b(?<!not\s)(?<!no\s)sensitive\s+(?:skin|scalp)\b", re.I), "sensitiveType", "sensitive"),
)

_NEGATED_CLAUSE_STRIP_RE = re.compile(
    r"\b(?:no|not|without|never\s+had|don'?t\s+have|do\s+not\s+have)\s+(?:any\s+)?(?:known\s+)?"
    r"[a-z]+(?:\s+[a-z]+){0,2}(?:\s+(?:or|and)\s+[a-z]+(?:\s+[a-z]+){0,2})?\b",
    re.I,
)


def extract_negations_and_facts(query: str) -> dict[str, Any]:
    """Detects negated clinical terms, excluded topics, and positive skin/scalp attributes."""
    text = str(query or "").strip()
    facts: dict[str, Any] = {}
    excluded_topics: set[str] = set()
    negated_terms: list[str] = []

    for pat, key, val, excl_topic in _NEGATION_PATTERNS:
        m = pat.search(text)
        if m:
            facts[key] = val
            negated_terms.append(m.group(0).lower())
            if key == "noAllergyOrSensitivity":
                facts["noAllergy"] = True
                facts["noSensitivity"] = True
            if excl_topic:
                excluded_topics.add(excl_topic)

    for pat, key, val in _POSITIVE_ATTRIBUTES:
        if pat.search(text):
            # Respect explicit contradiction like "not oily"
            if key == "skinType" and val == "oily" and facts.get("notOily"):
                continue
            if key == "skinType" and val == "dry" and facts.get("notDry"):
                continue
            facts[key] = val

    # Positive query text with negated clauses removed so "No allergy or sensitivity" NEVER searches "allergy"!
    positive_text = _NEGATED_CLAUSE_STRIP_RE.sub(" ", text)
    positive_text = re.sub(r"\s+", " ", positive_text).strip()

    return {
        "facts": facts,
        "excludedTopics": sorted(excluded_topics),
        "negatedTerms": negated_terms,
        "positiveText": positive_text,
    }


def classify_clinical_topic(
    query: str,
    memory: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Classifies the active clinical topic with negation safety and multi-turn carry-over."""
    mem = memory if isinstance(memory, dict) else {}
    neg_info = extract_negations_and_facts(query)
    pos_text = neg_info["positiveText"]
    excluded = set(neg_info["excludedTopics"])

    # Score explicit topic hits on positive (non-negated) text only
    hits: list[tuple[int, str]] = []
    for topic_id, spec in TOPIC_DEFINITIONS.items():
        if topic_id in excluded:
            continue
        matches = spec["patterns"].findall(pos_text)
        if matches:
            # Prefer explicit prep/myth questions when asked directly, and specific medical conditions over generic skin type
            if topic_id == "prep_aftercare_myths":
                priority_bonus = 7
            elif topic_id == "ingredients_education" and re.search(r"\b(?:what\s+ingredients|active\s+ingredients|retinoid|retinol|niacinamide|salicylic|azelaic|glycolic)\b", pos_text, re.I):
                priority_bonus = 6
            elif topic_id in {"dandruff_scalp", "hair_fall", "acne_scars", "pigmentation_melasma", "fungal_infections", "psoriasis_vitiligo", "laser_aesthetic", "moles_growths_cancer", "paediatric"}:
                priority_bonus = 5
            elif topic_id == "oily_dry_skin" and not re.search(r"\b(?:sunscreen|sunblock|spf|uv)\b|सनस्क्रीन", pos_text, re.I):
                priority_bonus = 4
            elif topic_id == "sunscreen_moisturizer":
                priority_bonus = 3
            else:
                priority_bonus = 1
            hits.append((len(matches) * 4 + priority_bonus, topic_id))

    hits.sort(reverse=True)
    prior_topic = str(mem.get("activeTopic") or "").strip()

    if hits:
        top_hit = hits[0][1]
        is_short_attribute_only = (
            len(pos_text.split()) <= 3
            and (
                top_hit == "oily_dry_skin"
                or bool(re.fullmatch(r"(?:oily|dry|normal|sensitive)\s+(?:scalp|skin)", pos_text, re.I))
            )
        )
        is_short_ingredient_followup = (
            top_hit == "ingredients_education"
            and len(pos_text.split()) <= 6
            and not re.search(r"\b(niacinamide|salicylic|retinol|retinoid|azelaic|glycolic|vitamin\s+c|benzoyl)\b", pos_text, re.I)
        )
        if (
            prior_topic
            and prior_topic in TOPIC_DEFINITIONS
            and prior_topic not in excluded
            and (is_short_attribute_only or is_short_ingredient_followup)
        ):
            active_topic = prior_topic
            secondary = [top_hit] + [t for _, t in hits[1:3] if t != top_hit]
            inherited = True
        else:
            active_topic = top_hit
            secondary = [t for _, t in hits[1:3]]
            inherited = False
    elif prior_topic and prior_topic in TOPIC_DEFINITIONS and prior_topic not in excluded:
        active_topic = prior_topic
        secondary = []
        inherited = True
    else:
        active_topic = ""
        secondary = []
        inherited = False

    # Build reformulated retrieval query: ONLY expand generic topic synonyms when inherited from memory
    # (and never inject unrelated procedures on laser_aesthetic!)
    reformulated_parts = []
    if pos_text:
        reformulated_parts.append(pos_text)
    if active_topic and inherited and active_topic != "laser_aesthetic":
        reformulated_parts.extend(TOPIC_DEFINITIONS[active_topic]["synonyms"][:4])
    merged_facts = {**(mem.get("patientFacts") or {}), **neg_info["facts"]}
    if active_topic == "dandruff_scalp" and merged_facts.get("scalpType"):
        reformulated_parts.append(f"{merged_facts['scalpType']} scalp dandruff")

    return {
        "activeTopic": active_topic,
        "secondaryTopics": secondary,
        "topicLabel": TOPIC_DEFINITIONS[active_topic]["label"] if active_topic in TOPIC_DEFINITIONS else "",
        "inheritedFromMemory": inherited,
        "excludedTopics": sorted(excluded),
        "negatedTerms": neg_info["negatedTerms"],
        "facts": neg_info["facts"],
        "mergedFacts": merged_facts,
        "positiveText": pos_text,
        "reformulatedQuery": " ".join(reformulated_parts).strip(),
    }


def _url_or_slug_matches_any(url_or_slug: str, needles: tuple[str, ...]) -> bool:
    low = str(url_or_slug or "").lower()
    return any(n in low for n in needles)


def is_card_compatible_with_topic(
    card_url: str,
    card_title: str,
    active_topic: str,
    excluded_topics: list[str] | set[str] | None = None,
) -> bool:
    """Hard relevance guard preventing cross-topic leakage (e.g. Acne/Cancer/Allergy on Dandruff)."""
    hay = f"{card_url} {card_title}".lower()
    excl = set(excluded_topics or ())

    # Never attach a card belonging to an explicitly negated topic (e.g. "No allergy" -> block Skin Allergy!)
    for ex_topic in excl:
        spec = TOPIC_DEFINITIONS.get(ex_topic)
        if spec and _url_or_slug_matches_any(hay, spec["allowed_slugs"]):
            return False

    if not active_topic or active_topic not in TOPIC_DEFINITIONS:
        return True

    spec = TOPIC_DEFINITIONS[active_topic]
    if _url_or_slug_matches_any(hay, spec["blocked_slugs"]):
        return False

    # Always allow core clinic utility pages ONLY if explicitly matched elsewhere; for guide/blog cards,
    # require alignment with allowed_slugs of the active topic!
    if card_url.startswith("/treatments/") or card_url.startswith("/blog/") or card_url.startswith("/conditions/"):
        return _url_or_slug_matches_any(hay, spec["allowed_slugs"])

    return True


def _meaningful_tokens(text: str) -> list[str]:
    raw = re.findall(r"[a-z0-9\u0900-\u097F\u0600-\u06FF]+", str(text or "").lower())
    out = []
    for tok in raw:
        if len(tok) < 3 or tok in STOP_WORDS:
            continue
        # Basic plural stemming for English tokens
        if tok.isascii() and len(tok) >= 5 and tok.endswith("s") and not tok.endswith(("ss", "is", "us")):
            tok = tok[:-1]
        out.append(tok)
    return list(dict.fromkeys(out))


def retrieve_grounded_knowledge(
    query: str,
    cms: dict[str, Any],
    memory: dict[str, Any] | None = None,
    *,
    max_cards: int = 3,
    min_score: float = 6.0,
) -> dict[str, Any]:
    """Unified, topic-aware, negation-safe retrieval with strict thresholds and abstention."""
    classification = classify_clinical_topic(query, memory=memory)
    active_topic = classification["activeTopic"]
    excluded_topics = set(classification["excludedTopics"])
    tokens = _meaningful_tokens(classification["reformulatedQuery"])

    if not tokens and not active_topic:
        return {
            **classification,
            "educationMatches": [],
            "cards": [],
            "abstained": True,
        }

    # 1. Rank Clinician-Reviewable Knowledge / Education Library entries first
    edu_scored: list[tuple[float, dict[str, Any]]] = []
    for entry in cms.get("knowledgeEntries", []):
        e_topic = str(entry.get("topic") or "").strip()
        if e_topic and e_topic in excluded_topics:
            continue
        if active_topic and e_topic and e_topic != active_topic and active_topic not in (entry.get("secondaryTopics") or []):
            # Keep education strictly on-topic when a specific topic is active
            if not (active_topic == "ingredients_education" and e_topic in {"acne_scars", "dandruff_scalp", "pigmentation_melasma", "oily_dry_skin", "sunscreen_moisturizer"}):
                continue

        title_l = str(entry.get("title") or "").lower()
        syns_l = " ".join(entry.get("synonyms") or []).lower()
        ans_l = str(entry.get("answer") or "").lower()

        score = 0.0
        if active_topic and e_topic == active_topic:
            score += 9.0
        for tok in tokens:
            if tok in title_l:
                score += 4.5
            elif tok in syns_l:
                score += 3.5
            elif tok in ans_l:
                score += 1.2

        if score >= min_score:
            edu_scored.append((score, entry))

    edu_scored.sort(key=lambda x: x[0], reverse=True)
    top_edu = [row[1] for row in edu_scored[:2]]

    # 2. Rank Published Website Guides, Journal Articles & FAQs with strict topic compatibility & dedupe
    card_scored: list[tuple[float, dict[str, str]]] = []
    seen_urls: set[str] = set()

    def _consider_card(url: str, title: str, badge: str, meta: str, hay: str, base_boost: float = 0.0):
        if not url or url in seen_urls:
            return
        # Never surface oily-skin-and-acne when the patient specifically reported dry skin
        if "oily-skin" in url.lower() and classification["mergedFacts"].get("skinType") == "dry":
            return
        if not is_card_compatible_with_topic(url, title, active_topic, excluded_topics):
            return
        title_l = title.lower()
        slug_l = url.lower()
        hay_l = hay.lower()

        score = base_boost
        matched_tokens = 0
        for tok in tokens:
            if tok in title_l or tok in slug_l:
                score += 6.5
                matched_tokens += 1
            elif tok in hay_l:
                score += 1.8
                matched_tokens += 1

        # Require at least one genuine token hit (or explicit link from top matched education entry)
        if score >= min_score and (matched_tokens >= 1 or base_boost >= min_score):
            seen_urls.add(url)
            card_scored.append((score, {"badge": badge, "title": title, "url": url, "meta": meta[:140]}))

    # Boost explicitly linked pages from matched approved education entries
    for edu in top_edu:
        u = str(edu.get("url") or "").strip()
        if u and u.startswith("/") and u not in {"/contact/", "/book-appointment/"}:
            # Find matching published title if available
            matched_t = next((t for t in cms.get("treatments", []) if t.get("url") == u), None)
            matched_b = next((b for b in cms.get("journal", []) if b.get("url") == u), None)
            if matched_t:
                _consider_card(u, matched_t["shortTitle"], "Guide", matched_t.get("summary", ""), matched_t.get("title", ""), base_boost=8.5)
            elif matched_b:
                _consider_card(u, matched_b["title"], "Journal", matched_b.get("summary", ""), matched_b.get("title", ""), base_boost=8.0)

    for item in cms.get("treatments", []):
        _consider_card(
            item.get("url", ""),
            item.get("shortTitle") or item.get("title", ""),
            "Guide",
            item.get("summary", ""),
            f"{item.get('shortTitle', '')} {item.get('title', '')} {item.get('summary', '')}",
        )

    for item in cms.get("journal", []):
        _consider_card(
            item.get("url", ""),
            item.get("title", ""),
            "Journal",
            item.get("summary", ""),
            f"{item.get('title', '')} {item.get('summary', '')}",
        )

    for item in cms.get("faqs", []):
        u = item.get("url") or ""
        if u and u != "/contact/":
            _consider_card(
                u,
                item.get("question", ""),
                "Clinic FAQ",
                item.get("answer", ""),
                f"{item.get('question', '')} {item.get('answer', '')}",
            )

    card_scored.sort(key=lambda x: x[0], reverse=True)
    # Symptom-description -> guide bridge: when a clinical condition topic is clearly identified via
    # lay/clinical descriptors (e.g. "brown butterfly patches" -> melasma, "chalk-white spots" -> vitiligo,
    # "scaly plaques" -> psoriasis, "4 year old" -> children's dermatology) and direct token search found 0 cards,
    # expand strictly within that active topic's vetted synonyms (never cross-topic!).
    if not card_scored and active_topic and active_topic in TOPIC_DEFINITIONS and active_topic != "laser_aesthetic":
        concept_tokens: list[str] = []
        low_pos = classification["positiveText"].lower()
        if active_topic == "psoriasis_vitiligo":
            if re.search(r"white|depigment|leukoderma|safed", low_pos):
                concept_tokens = ["vitiligo"]
            elif re.search(r"plaque|scale|silvery|psoriasis", low_pos):
                concept_tokens = ["psoriasis"]
        elif active_topic == "pigmentation_melasma":
            if re.search(r"butterfly|cheek|melasma|jhaiya", low_pos):
                concept_tokens = ["melasma", "pigmentation"]
            elif re.search(r"neck|acanthosis", low_pos):
                concept_tokens = ["black-neck", "acanthosis"]
            elif re.search(r"lip", low_pos):
                concept_tokens = ["dark-lips"]
        elif active_topic == "paediatric":
            concept_tokens = ["child", "eczema"]
        elif active_topic == "moles_growths_cancer":
            if re.search(r"changing\s+mole|cancer|melanoma", low_pos):
                concept_tokens = ["skin-cancer", "mole"]
        else:
            concept_tokens = _meaningful_tokens(" ".join(TOPIC_DEFINITIONS[active_topic]["synonyms"][:3]))

        if concept_tokens:
            orig_tokens = tokens
            tokens = concept_tokens
            for item in cms.get("treatments", []):
                _consider_card(
                    item.get("url", ""),
                    item.get("shortTitle") or item.get("title", ""),
                    "Guide",
                    item.get("summary", ""),
                    f"{item.get('shortTitle', '')} {item.get('title', '')} {item.get('summary', '')}",
                )
            tokens = orig_tokens
            card_scored.sort(key=lambda x: x[0], reverse=True)

    top_cards = [row[1] for row in card_scored[:max_cards]]

    return {
        **classification,
        "educationMatches": top_edu,
        "cards": top_cards,
        "abstained": len(top_edu) == 0 and len(top_cards) == 0,
    }
