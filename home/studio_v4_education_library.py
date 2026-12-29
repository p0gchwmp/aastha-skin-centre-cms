"""Phase 10.1D — Clinician-Reviewable Dermatology Education Library.

Provides structured, evidence-grounded general dermatology education covering all 11 essential
patient domains, clearly distinguishing general ingredient/routine education from individualized
diagnosis or prescription, and strictly avoiding arbitrary commercial brand endorsements.

Wagtail Governance:
- Live published `DermaDewKnowledgeEntry` records in Wagtail ALWAYS take precedence over these
  baseline educational templates by `slug`.
- If Dr. Cheena Langer creates a Wagtail `DermaDewKnowledgeEntry` with the same `slug` and marks
  it `is_active=False` or `review_status="archived"`, that entry is **withdrawn** from Derma Dew.
- Every baseline entry is clearly tagged `reviewStatus: "pending_clinician_review"` until approved
  in Wagtail by Dr. Cheena Langer (`reviewStatus: "approved"`).
"""

from __future__ import annotations

from typing import Any

BASELINE_EDUCATION_LIBRARY: list[dict[str, Any]] = [
    {
        "slug": "edu-dandruff-shampoo-oily-scalp",
        "title": "Dandruff & Oily Scalp Shampoo Ingredient Guide",
        "topic": "dandruff_scalp",
        "secondaryTopics": ["ingredients_education"],
        "category": "approved_response",
        "synonyms": [
            "dandruff", "dandruff shampoo", "oily scalp", "flaky scalp", "seborrheic dermatitis",
            "ketoconazole", "zinc pyrithione", "selenium sulfide", "piroctone olamine", "salicylic acid shampoo",
            "anti dandruff shampoo", "rusi", "itchy flaky scalp",
        ],
        "answer": (
            "Dandruff (mild seborrheic dermatitis) is commonly linked to excess scalp oil and Malassezia yeast. "
            "For general education (not a personal prescription), dermatologists typically discuss over-the-counter anti-dandruff "
            "shampoo ingredient classes rather than specific commercial brands: "
            "(1) Ketoconazole (1%–2%) or Ciclopirox — antifungal ingredients targeting yeast overgrowth; "
            "(2) Zinc pyrithione or Piroctone olamine — gentle everyday options for mild recurring flaking; "
            "(3) Selenium sulfide — helpful for heavier oiliness and flaking; "
            "(4) Salicylic acid — helps loosen stubborn scalp scale, especially on oily scalps. "
            "General routine tip: apply the lather onto the scalp itself, leave it on for 3–5 minutes before rinsing, and use 2–3 times weekly (alternating with a gentle mild cleanser if you wash daily). "
            "Because persistent flaking can sometimes mimic scalp psoriasis or contact dermatitis, an in-person dermatology check is helpful if scaling is thick, painful, red, spreading beyond the hairline, or unchanged after 3–4 weeks."
        ),
        "citation": "Aastha Dermatology Patient Education Library — Scalp & Dandruff (General Ingredient Education)",
        "url": "/treatments/seborrheic-dermatitis-dandruff/",
        "reviewStatus": "pending_clinician_review",
        "sourceType": "general_dermatology_education",
    },
    {
        "slug": "edu-acne-and-acne-scars",
        "title": "Acne, Pimples & Post-Acne Scars Overview",
        "topic": "acne_scars",
        "secondaryTopics": ["ingredients_education"],
        "category": "approved_response",
        "synonyms": [
            "acne", "pimples", "breakouts", "blackheads", "whiteheads", "acne scars", "post acne marks",
            "salicylic acid", "benzoyl peroxide", "adapalene", "niacinamide", "muhase", "daane",
        ],
        "answer": (
            "Acne develops from a mix of excess oil (sebum), clogged pores, inflammation, and Cutibacterium acnes bacteria. "
            "In general dermatology education: gentle non-comedogenic cleansing, oil-free moisturizing, and broad-spectrum sunscreen form the base routine. "
            "Commonly discussed active ingredient classes include salicylic acid (BHA, helps unclog oily pores), benzoyl peroxide (reduces acne bacteria), "
            "niacinamide (supports barrier & oil balance), and topical retinoids such as adapalene (supports pore turnover — introduced slowly at night with moisturizer and daytime SPF). "
            "Avoid picking or squeezing lesions, as that deepens red/brown post-acne marks and indented scars. "
            "Professional dermatologist evaluation is recommended for painful deep nodules/cysts, scarring, widespread breakouts, or if you are pregnant or planning pregnancy."
        ),
        "citation": "Aastha Dermatology Patient Education Library — Acne & Scars",
        "url": "/treatments/acne-treatment/",
        "reviewStatus": "pending_clinician_review",
        "sourceType": "general_dermatology_education",
    },
    {
        "slug": "edu-oily-and-dry-skin",
        "title": "Oily, Dry & Combination Skin Care Basics",
        "topic": "oily_dry_skin",
        "secondaryTopics": ["sunscreen_moisturizer"],
        "category": "approved_response",
        "synonyms": [
            "oily skin", "dry skin", "combination skin", "skin barrier", "face wash", "cleanser",
            "greasy skin", "flaky dry face", "dehydrated skin", "ceramides",
        ],
        "answer": (
            "Understanding skin type helps keep routines simple and barrier-friendly: "
            "For oily skin, harsh stripping soaps or scrubbing often backfire by irritating the barrier — a gentle foaming or mild salicylic-acid cleanser twice daily, a lightweight oil-free gel moisturizer, and a matte non-comedogenic sunscreen usually work best. "
            "For dry or flaky skin, use a lukewarm water rinse with a fragrance-free creamy syndet cleanser, apply a ceramide/glycerin/petrolatum-based moisturizer on slightly damp skin immediately after bathing, and avoid over-exfoliating. "
            "For combination skin, keep cleansing gentle across the whole face and layer richer moisturizer only on drier cheeks. "
            "If dryness comes with persistent redness, cracking, oozing, or intense itching, an in-person dermatologist assessment helps rule out eczema or contact dermatitis."
        ),
        "citation": "Aastha Dermatology Patient Education Library — Skin Barrier & Daily Care",
        "url": "/blog/oily-skin-and-acne/",
        "reviewStatus": "pending_clinician_review",
        "sourceType": "general_dermatology_education",
    },
    {
        "slug": "edu-hair-fall-overview",
        "title": "Hair Fall Causes & Scalp Care Education",
        "topic": "hair_fall",
        "secondaryTopics": ["dandruff_scalp"],
        "category": "approved_response",
        "synonyms": [
            "hair fall", "hair loss", "hair thinning", "alopecia", "shedding", "baal jhadna",
            "telogen effluvium", "pattern hair loss", "prp hair", "gfc", "wal tshun",
        ],
        "answer": (
            "Normal daily shedding is roughly 50–100 hairs, but sustained thinning or sudden heavy shedding can have distinct causes: "
            "temporary shedding after fever, stress, surgery, or nutritional deficiencies (telogen effluvium); genetic pattern thinning (androgenetic alopecia); "
            "patchy hair loss (alopecia areata); or scalp inflammation/dandruff. "
            "Gentle scalp hygiene, avoiding tight traction hairstyles and excessive heat styling, and balanced protein/iron nutrition support general hair health, "
            "while targeted medical treatments depend on identifying the exact hair-loss type via scalp examination and, where needed, blood work."
        ),
        "citation": "Aastha Dermatology Patient Education Library — Hair Fall & Scalp Health",
        "url": "/treatments/hair-fall-treatment/",
        "reviewStatus": "pending_clinician_review",
        "sourceType": "general_dermatology_education",
    },
    {
        "slug": "edu-sunscreen-and-moisturizers",
        "title": "Sunscreen (SPF/PA) & Moisturiser Selection Guide",
        "topic": "sunscreen_moisturizer",
        "secondaryTopics": ["oily_dry_skin", "pigmentation_melasma"],
        "category": "approved_response",
        "synonyms": [
            "sunscreen", "sunblock", "spf", "pa+++", "moisturizer", "moisturiser", "ceramides",
            "hyaluronic acid", "broad spectrum", "reapply sunscreen", "sun protection",
        ],
        "answer": (
            "Daily broad-spectrum sun protection (SPF 30 or higher with UVA/PA+++ or PA++++ rating) is one of the highest-value dermatology habits — especially in Jammu's high UV exposure and for melasma, pigmentation, or post-acne marks. "
            "General selection guide by feel (not brand endorsements): lightweight fluid/gel non-comedogenic sunscreens suit oily or acne-prone skin; "
            "creamy hydrating formulas or mineral filters (zinc oxide / titanium dioxide) are often better tolerated on dry or easily irritated skin. "
            "Apply generously (~two finger-lengths for face and neck) 15 minutes before sun exposure and reapply every 2–3 hours outdoors. "
            "Pair with a fragrance-free moisturizer containing humectants (glycerin, hyaluronic acid) and barrier lipids (ceramides) matched to your skin's oiliness."
        ),
        "citation": "Aastha Dermatology Patient Education Library — Photoprotection & Moisturisers",
        "url": "/treatments/sun-damage-freckles/",
        "reviewStatus": "pending_clinician_review",
        "sourceType": "general_dermatology_education",
    },
    {
        "slug": "edu-pigmentation-melasma",
        "title": "Pigmentation, Melasma & Uneven Skin Tone Guide",
        "topic": "pigmentation_melasma",
        "secondaryTopics": ["sunscreen_moisturizer", "ingredients_education"],
        "category": "approved_response",
        "synonyms": [
            "melasma", "pigmentation", "hyperpigmentation", "dark spots", "jhaiya", "uneven tone",
            "azelaic acid", "niacinamide", "vitamin c", "kojic acid", "tranexamic", "tanning",
        ],
        "answer": (
            "Facial pigmentation can arise from melasma (hormonal + UV/visible-light driven patches), post-inflammatory marks after acne/rashes, or sun spots. "
            "Strict daily broad-spectrum sunscreen (often tinted iron-oxide formulas for visible-light protection in melasma) is essential because even brief sun exposure darkens patches quickly. "
            "Commonly studied gentle brightening ingredient classes include azelaic acid, niacinamide, vitamin C, kojic acid, and alpha arbutin. "
            "Avoid unprescribed triple-combination or high-potency steroid 'fairness' creams, which commonly cause rebound darkening, skin thinning, and redness. "
            "A dermatologist can distinguish epidermal vs deeper dermal pigment and tailor safe, gradual care."
        ),
        "citation": "Aastha Dermatology Patient Education Library — Pigmentation & Melasma",
        "url": "/treatments/melasma-treatment/",
        "reviewStatus": "pending_clinician_review",
        "sourceType": "general_dermatology_education",
    },
    {
        "slug": "edu-common-skin-infections",
        "title": "Common Fungal & Contagious Skin Infections",
        "topic": "fungal_infections",
        "secondaryTopics": ["itching_allergy_eczema"],
        "category": "approved_response",
        "synonyms": [
            "fungal infection", "ringworm", "tinea", "daad", "jock itch", "athletes foot",
            "scabies", "molluscum", "steroid cream", "itchy ring rash",
        ],
        "answer": (
            "Superficial fungal infections (ringworm/tinea) thrive in warm, humid skin folds and often present as itchy rings or expanding scaly patches. "
            "Key general precautions: keep affected areas clean and dry, wear loose breathable cotton clothing, avoid sharing towels or combs, and wash bedding regularly. "
            "Crucial caution: avoid over-the-counter mixed steroid + antifungal creams — steroids temporarily mask redness while making fungal infections deeper, widespread, and harder to clear (tinea incognito). "
            "Because fungal rashes, eczema, and psoriasis can look similar, confirming the diagnosis in person ensures the right targeted antifungal course and full duration."
        ),
        "citation": "Aastha Dermatology Patient Education Library — Common Skin Infections",
        "url": "/treatments/fungal-infection-treatment/",
        "reviewStatus": "pending_clinician_review",
        "sourceType": "general_dermatology_education",
    },
    {
        "slug": "edu-skincare-ingredients",
        "title": "Skincare Active Ingredients — Educational Primer",
        "topic": "ingredients_education",
        "secondaryTopics": ["acne_scars", "dandruff_scalp", "pigmentation_melasma", "oily_dry_skin", "itching_allergy_eczema", "sunscreen_moisturizer"],
        "category": "approved_response",
        "synonyms": [
            "niacinamide", "salicylic acid", "retinol", "retinoid", "azelaic acid", "vitamin c",
            "glycolic acid", "aha", "bha", "ceramides", "benzoyl peroxide", "skincare ingredients",
        ],
        "answer": (
            "Here is a general educational summary of widely studied dermatology ingredients (always introduce one new active at a time and patch-test): "
            "• Salicylic acid (BHA): oil-soluble exfoliant useful for oily pores, blackheads, and scalp scale. "
            "• Niacinamide (2%–5%): supports the skin barrier, calms redness, and helps balance surface oil. "
            "• Azelaic acid: gentle multi-tasker for uneven tone, redness, and mild breakouts. "
            "• Retinoids (retinol/adapalene): nighttime cell-turnover actives for acne and texture; avoid during pregnancy and pair with moisturizer + daytime SPF. "
            "• Vitamin C: daytime antioxidant supporting radiance alongside sunscreen. "
            "• Ceramides & Glycerin: barrier-repair basics suitable for almost every routine. "
            "Layering too many strong acids or retinoids together often causes barrier irritation rather than faster results."
        ),
        "citation": "Aastha Dermatology Patient Education Library — Active Ingredients",
        "url": "/treatments/",
        "reviewStatus": "pending_clinician_review",
        "sourceType": "general_dermatology_education",
    },
    {
        "slug": "edu-treatment-prep-and-aftercare",
        "title": "Dermatology Procedure Preparation & Aftercare",
        "topic": "prep_aftercare_myths",
        "secondaryTopics": ["laser_aesthetic", "sunscreen_moisturizer"],
        "category": "approved_response",
        "synonyms": [
            "treatment preparation", "aftercare", "before laser", "after chemical peel",
            "post procedure care", "before consultation", "what to avoid before laser",
        ],
        "answer": (
            "General dermatology procedure guidance (always follow the specific written instructions given at your clinic visit): "
            "Before lasers or chemical peels, patients are typically advised to avoid heavy sun tanning, harsh scrubs, waxing/threading (for laser hair reduction, shaving rather than root-pulling is usually discussed), and irritating actives for a few days prior. "
            "After in-clinic procedures, gentle soap-free cleansing, bland barrier moisturizer, strict sun protection, and avoiding picking flaking skin help healing smoothly. "
            "Bring a list of current creams, supplements, and medical history to your appointment so Dr. Cheena Langer can tailor exact pre- and post-care safely."
        ),
        "citation": "Aastha Dermatology Patient Education Library — Preparation & Aftercare",
        "url": "/treatments/",
        "reviewStatus": "pending_clinician_review",
        "sourceType": "general_dermatology_education",
    },
    {
        "slug": "edu-common-dermatology-myths",
        "title": "Common Skin & Hair Care Misconceptions",
        "topic": "prep_aftercare_myths",
        "secondaryTopics": ["acne_scars", "hair_fall", "sunscreen_moisturizer"],
        "category": "approved_response",
        "synonyms": [
            "misconceptions", "skincare myths", "toothpaste on pimple", "lemon on face",
            "shaving thicker hair", "oiling cures dandruff", "oily skin no moisturizer",
        ],
        "answer": (
            "Several widespread home habits actually worsen skin and scalp conditions: "
            "• Heavy hair oiling does NOT cure dandruff — excess oil feeds Malassezia yeast and often increases flaking on oily scalps. "
            "• Applying lemon juice, baking soda, or toothpaste to pimples can cause chemical burns and darker post-inflammatory marks. "
            "• Oily skin still benefits from a lightweight non-comedogenic moisturizer and sunscreen. "
            "• Shaving does not make hair grow thicker; the blunt tip only feels coarser temporarily. "
            "• Over-the-counter steroid 'glow' creams thin the skin and trigger rebound pigmentation or stubborn rashes."
        ),
        "citation": "Aastha Dermatology Patient Education Library — Evidence vs Myths",
        "url": "/blog/",
        "reviewStatus": "pending_clinician_review",
        "sourceType": "general_dermatology_education",
    },
    {
        "slug": "edu-when-to-see-dermatologist",
        "title": "When Professional Dermatology Evaluation Is Appropriate",
        "topic": "prep_aftercare_myths",
        "secondaryTopics": ["moles_growths_cancer", "itching_allergy_eczema"],
        "category": "approved_response",
        "synonyms": [
            "when to see a dermatologist", "when should i consult", "red flags", "see a skin doctor",
            "persistent rash", "changing mole", "severe acne",
        ],
        "answer": (
            "General OTC skincare is fine for mild dryness or occasional flaking, but an in-person dermatologist evaluation is appropriate when: "
            "(1) a rash, dandruff, or breakout persists or worsens after 3–4 weeks of gentle OTC care; "
            "(2) lesions are painful, oozing, spreading rapidly, scarring, or disrupting sleep; "
            "(3) a mole or dark spot changes size, shape, colour, or bleeds; "
            "(4) hair thinning is progressive or patchy; or "
            "(5) you have significant underlying medical conditions (such as diabetes, immune conditions, pregnancy, or systemic medications) where product and drug safety must be reviewed directly."
        ),
        "citation": "Aastha Dermatology Patient Education Library — Clinical Triage Guidance",
        "url": "/book-appointment/",
        "reviewStatus": "pending_clinician_review",
        "sourceType": "general_dermatology_education",
    },
]


def merge_wagtail_and_education_library(
    wagtail_entries: list[dict[str, Any]],
    withdrawn_slugs: set[str] | None = None,
    *,
    include_unreviewed_baseline: bool = False,
) -> list[dict[str, Any]]:
    """Merges live Wagtail `DermaDewKnowledgeEntry` records with baseline education entries.

    Clinical governance rule (Phase 10.1D Release Freeze):
    - Only Wagtail entries explicitly marked `reviewStatus == "approved"` are publicly authoritative.
    - When `include_unreviewed_baseline=False` (the production default), NONE of the 11
      `pending_clinician_review` baseline templates are emitted into live assistant knowledge,
      and any unapproved/draft Wagtail entries are excluded.
    - When `include_unreviewed_baseline=True` (private clinician/owner preview or offline eval),
      unreviewed baseline entries are included strictly tagged `isPubliclyAuthoritative=False`
      and `reviewStatus="pending_clinician_review"`, unless overridden or withdrawn in Wagtail.
    """
    withdrawn = set(withdrawn_slugs or ())
    merged: list[dict[str, Any]] = []
    override_slugs: set[str] = set()

    for entry in wagtail_entries:
        slug = str(entry.get("slug") or "")
        status = str(entry.get("reviewStatus") or "draft")
        if slug in withdrawn or status == "archived":
            continue
        if not include_unreviewed_baseline and status != "approved":
            continue
        item = dict(entry)
        item["isPubliclyAuthoritative"] = status == "approved"
        override_slugs.add(slug)
        merged.append(item)

    if not include_unreviewed_baseline:
        return merged

    for base in BASELINE_EDUCATION_LIBRARY:
        slug = base["slug"]
        if slug in withdrawn or slug in override_slugs:
            continue
        item = dict(base)
        item["isPubliclyAuthoritative"] = False
        merged.append(item)
    return merged
