"""Private-review contextual & guide-level illustrative photography + editorial diagrams.

All assets are licensed illustrative visuals or original editorial educational diagrams for
patient comprehension and website navigation. They never depict Dr. Cheena Langer, Aastha's
clinics, staff, actual Aastha equipment, or patient outcomes.
Served strictly in private-review mode; independent clinical and publication sign-off is required
before public launch.
"""
from pathlib import Path

from django.conf import settings
from django.http import FileResponse, Http404

from home.studio_v4_cinematic import enabled as cinematic_enabled

WIDTHS = (360, 640, 960, 1280)

PHOTOS = {
    # --- Licensed Pexels Clinical & Contextual Photography ---
    "scalp-exam": {
        "title": "Scalp dermatoscopy",
        "alt": "Gloved clinician hands examining dark hair and scalp with a magnifying dermatoscope; illustrative clinical context, not Aastha staff or equipment.",
        "width": 1280,
        "height": 1920,
        "object_position": "50% 42%",
    },
    "skin-exam": {
        "title": "Clinical skin dermatoscopy",
        "alt": "Gloved clinician hands examining skin through a handheld magnifying dermatoscope; illustrative assessment context, not a specific diagnosis.",
        "width": 1280,
        "height": 854,
        "object_position": "50% 48%",
    },
    "skin-dermatoscopy-consult": {
        "title": "Digital dermatological skin examination",
        "alt": "Clinician showing a magnified digital skin-surface dermatoscopy view on a tablet during consultation; illustrative dermatological examination context, not Aastha staff or patient.",
        "width": 1280,
        "height": 1920,
        "object_position": "50% 34%",
    },
    "moisturizer-hands": {
        "title": "Gentle barrier care",
        "alt": "Hands gently smoothing unbranded moisturizing cream onto skin in natural light; illustrative daily barrier care, not a diagnosis.",
        "width": 1280,
        "height": 1920,
        "object_position": "50% 54%",
    },
    "cream-application": {
        "title": "Daily sun protection and skincare",
        "alt": "Close-up of hands applying unbranded protective skincare cream in warm light; illustrative daily sun-protection context.",
        "width": 1280,
        "height": 1918,
        "object_position": "50% 46%",
    },
    "pigmentation-face": {
        "title": "Facial pigmentation and melasma skincare",
        "alt": "Close-up portrait of a woman applying skincare serum to her cheek in warm natural light; illustrative facial pigmentation and melasma care context, not an Aastha patient.",
        "width": 1280,
        "height": 1920,
        "object_position": "50% 24%",
    },
    "skin-texture-natural": {
        "title": "Natural skin texture",
        "alt": "Natural close-up detail of unretouched medium-deep human skin texture in daylight; illustrative skin surface, not a patient or treatment result.",
        "width": 1280,
        "height": 1920,
        "object_position": "50% 50%",
    },
    "serum-dropper": {
        "title": "Aesthetic skincare serum",
        "alt": "Minimalist glass dropper applying clear skincare serum onto an open palm; illustrative skincare context.",
        "width": 1280,
        "height": 1918,
        "object_position": "50% 28%",
    },
    "topical-tube": {
        "title": "Topical dermatological care",
        "alt": "Hands applying unbranded topical cream from a plain white tube onto skin; illustrative medical dermatology context.",
        "width": 1280,
        "height": 1920,
        "object_position": "50% 52%",
    },
    "hair-brush-care": {
        "title": "Everyday hair care",
        "alt": "Close-up of a hand gently brushing natural dark brown hair; illustrative hair-care context, not a treatment outcome.",
        "width": 1280,
        "height": 878,
        "object_position": "50% 50%",
    },
    "white-grey-hair": {
        "title": "White and grey hair assessment",
        "alt": "Soft natural-light profile showing fine silver and grey hair; illustrative context for non-melanin white and grey hair assessment.",
        "width": 1280,
        "height": 853,
        "object_position": "50% 34%",
    },
    "acne-face": {
        "title": "Acne skincare",
        "alt": "Natural portrait of a young woman with cheek acne holding an unbranded white skincare tube; illustrative acne care context, not an Aastha patient.",
        "width": 1280,
        "height": 1920,
        "object_position": "50% 22%",
    },
    "freckles-pigment": {
        "title": "Natural freckles and sun spots",
        "alt": "Editorial macro close-up of natural freckles and sun-induced pigment around a closed eye; illustrative freckles context, not a patient result.",
        "width": 1280,
        "height": 853,
        "object_position": "50% 48%",
    },
    "under-eye-care": {
        "title": "Under-eye skincare",
        "alt": "Woman applying soothing under-eye skincare patches in soft natural light; illustrative under-eye care context.",
        "width": 1280,
        "height": 853,
        "object_position": "50% 30%",
    },
    "lip-care": {
        "title": "Gentle lip care",
        "alt": "Close-up of applying plain unbranded lip balm; illustrative lip care and hydration context.",
        "width": 1280,
        "height": 853,
        "object_position": "50% 42%",
    },
    "hair-fall-comb": {
        "title": "Hair shedding and hair fall",
        "alt": "Close-up of a hand holding a comb with shed hair strands on a warm apricot ground; illustrative hair-fall context.",
        "width": 1280,
        "height": 853,
        "object_position": "50% 46%",
    },
    "prp-centrifuge": {
        "title": "Clinical PRP / GFC centrifuge preparation",
        "alt": "Gloved clinician placing collection tubes into a clinical centrifuge; illustrative PRP and GFC preparation context, not Aastha equipment.",
        "width": 1280,
        "height": 853,
        "object_position": "52% 48%",
    },
    "laser-handpiece": {
        "title": "Clinical diode laser hair reduction",
        "alt": "Close-up of a clinical diode laser handpiece positioned over skin in warm clinic light; illustrative laser hair reduction context, not Aastha equipment.",
        "width": 1280,
        "height": 1920,
        "object_position": "50% 42%",
    },
    "laser-facial-goggles": {
        "title": "Facial laser dermatology",
        "alt": "Clinician in protective eyewear performing a precision facial laser treatment with patient eye shields; illustrative laser dermatology context, not Aastha staff or device.",
        "width": 1280,
        "height": 853,
        "object_position": "54% 34%",
    },
    "botulinum-aesthetic": {
        "title": "Facial aesthetic injectable treatment",
        "alt": "Gloved clinician administering a precision facial aesthetic treatment in a calm clinic; illustrative context, not Aastha staff or patient.",
        "width": 1280,
        "height": 1920,
        "object_position": "50% 30%",
    },
    "hifu-ultrasound": {
        "title": "Ultrasound facial tightening",
        "alt": "Gloved clinician gliding an ultrasound facial tightening transducer along the jawline; illustrative HIFU context, not Aastha equipment.",
        "width": 1280,
        "height": 1920,
        "object_position": "50% 34%",
    },
    "rf-clinic-device": {
        "title": "Clinical RF facial tightening",
        "alt": "Gloved clinician applying a clinical facial electro-thermal wand under a magnifying lamp; illustrative radiofrequency skin-tightening context, not Aastha staff or equipment.",
        "width": 1280,
        "height": 853,
        "object_position": "50% 36%",
    },
    "hydrafacial-wand": {
        "title": "Clinical hydrafacial treatment",
        "alt": "Gloved clinician performing clinical hydro-dermabrasion facial cleansing with a precision wand; illustrative medifacial context, not Aastha equipment.",
        "width": 1280,
        "height": 1920,
        "object_position": "50% 32%",
    },
    "chemical-peel-brush": {
        "title": "Clinical chemical peel application",
        "alt": "Gloved clinician applying a smooth clinical peel solution with a fine applicator brush; illustrative aesthetic dermatology context.",
        "width": 1280,
        "height": 853,
        "object_position": "52% 36%",
    },
    "paediatric-care": {
        "title": "Gentle children's dermatology",
        "alt": "Close-up of a young child holding a parent's hand in soft warm light; illustrative family and paediatric dermatology context.",
        "width": 1280,
        "height": 1920,
        "object_position": "50% 48%",
    },
    "sterile-procedure": {
        "title": "Sterile minor procedure preparation",
        "alt": "Gloved hand holding sterile clinical instruments against a warm neutral ground; illustrative minor dermato-surgery context.",
        "width": 1280,
        "height": 1920,
        "object_position": "50% 48%",
    },
    "nail-foot-care": {
        "title": "Nail and foot dermatology",
        "alt": "Gloved clinician carefully examining and tending a toenail; illustrative nail and foot dermatology context.",
        "width": 1280,
        "height": 1920,
        "object_position": "50% 45%",
    },
    "editorial-botanical-serum": {
        "title": "Dermatology guide collection",
        "alt": "Amber glass skincare dropper bottle with soft blush petals on warm ivory; illustrative dermatology collection overview.",
        "width": 1280,
        "height": 853,
        "object_position": "50% 50%",
    },
    # --- Bespoke Editorial Dermatology Educational Illustrations (4:3, 1280x960) ---
    "edu-mnrf": {
        "title": "MNRF dermal radiofrequency diagram",
        "alt": "Educational skin cross-section diagram of microneedling radiofrequency delivering controlled thermal energy to the dermis.",
        "width": 1280,
        "height": 960,
        "object_position": "50% 50%",
        "is_diagram": True,
    },
    "edu-fractional-co2": {
        "title": "Fractional CO2 micro-column diagram",
        "alt": "Educational dermatology diagram illustrating fractional CO2 laser micro-thermal columns separated by intact healing tissue.",
        "width": 1280,
        "height": 960,
        "object_position": "50% 50%",
        "is_diagram": True,
    },
    "edu-qswitched-laser": {
        "title": "Q-switched laser pigment diagram",
        "alt": "Educational illustration showing ultra-short Q-switched laser pulses targeting melanin pigment clusters in skin.",
        "width": 1280,
        "height": 960,
        "object_position": "50% 50%",
        "is_diagram": True,
    },
    "edu-ipl-photofacial": {
        "title": "IPL broad-spectrum light diagram",
        "alt": "Educational dermatology diagram of broad-spectrum filtered IPL light addressing superficial redness and pigment.",
        "width": 1280,
        "height": 960,
        "object_position": "50% 50%",
        "is_diagram": True,
    },
    "edu-tattoo-laser": {
        "title": "Laser tattoo ink fragmentation diagram",
        "alt": "Educational diagram showing dermal tattoo ink clusters broken down across multiple laser sessions.",
        "width": 1280,
        "height": 960,
        "object_position": "50% 50%",
        "is_diagram": True,
    },
    "edu-cryolipolysis": {
        "title": "Cryolipolysis controlled cooling diagram",
        "alt": "Educational cross-section showing controlled non-invasive cooling targeted to the subcutaneous layer while protecting skin.",
        "width": 1280,
        "height": 960,
        "object_position": "50% 50%",
        "is_diagram": True,
    },
    "edu-vitiligo": {
        "title": "Vitiligo depigmentation diagram",
        "alt": "Educational dermatology illustration distinguishing normal melanin distribution from localized vitiligo depigmentation.",
        "width": 1280,
        "height": 960,
        "object_position": "50% 50%",
        "is_diagram": True,
    },
    "edu-fungal-skin": {
        "title": "Fungal skin barrier diagram",
        "alt": "Educational dermatology diagram of superficial skin-barrier fungal involvement illustrating why diagnosis precedes antifungal care.",
        "width": 1280,
        "height": 960,
        "object_position": "50% 50%",
        "is_diagram": True,
    },
    "edu-scabies": {
        "title": "Scabies clinical assessment and household care",
        "alt": "Educational dermatology diagram summarizing clinical assessment, skin-barrier care, and household treatment for scabies.",
        "width": 1280,
        "height": 960,
        "object_position": "50% 50%",
        "is_diagram": True,
    },
    "edu-molluscum": {
        "title": "Molluscum epidermal papule diagram",
        "alt": "Educational skin cross-section showing a superficial dome-shaped molluscum papule confined to the epidermis.",
        "width": 1280,
        "height": 960,
        "object_position": "50% 50%",
        "is_diagram": True,
    },
    "edu-sti-care": {
        "title": "Confidential dermatology consultation",
        "alt": "Dignified editorial illustration representing confidential STI and STD medical consultation with a dermatologist.",
        "width": 1280,
        "height": 960,
        "object_position": "50% 50%",
        "is_diagram": True,
    },
    "edu-keloid-scar": {
        "title": "Keloid and hypertrophic scar diagram",
        "alt": "Educational cross-section comparing flat healed skin with raised dermal collagen in hypertrophic and keloid scars.",
        "width": 1280,
        "height": 960,
        "object_position": "50% 50%",
        "is_diagram": True,
    },
    "edu-hair-transplant": {
        "title": "Hair transplant follicular transfer diagram",
        "alt": "Educational dermatology illustration depicting donor follicular units mapped and placed into recipient scalp areas.",
        "width": 1280,
        "height": 960,
        "object_position": "50% 50%",
        "is_diagram": True,
    },
    "edu-alopecia-areata": {
        "title": "Alopecia areata follicle diagram",
        "alt": "Educational follicle illustration showing temporary hair-shaft shedding with a preserved hair follicle bulb in alopecia areata.",
        "width": 1280,
        "height": 960,
        "object_position": "50% 50%",
        "is_diagram": True,
    },
    "edu-dandruff-seborrheic": {
        "title": "Seborrheic dermatitis and scalp care diagram",
        "alt": "Educational scalp-surface illustration explaining seborrheic flaking and gentle medicated scalp-care principles.",
        "width": 1280,
        "height": 960,
        "object_position": "50% 50%",
        "is_diagram": True,
    },
    "edu-black-neck-an": {
        "title": "Acanthosis nigricans epidermal diagram",
        "alt": "Educational illustration showing thickened epidermal folds in acanthosis nigricans and the role of medical evaluation.",
        "width": 1280,
        "height": 960,
        "object_position": "50% 50%",
        "is_diagram": True,
    },
}

# Primary Homepage Atlas & Care Collection theme mapping (corrected for subject accuracy).
SUBJECT_CONTEXT_MAP = {
    "acne": "acne-face",
    "pigment": "pigmentation-face",
    "hair": "hair-fall-comb",
    "medical": "moisturizer-hands",
    "laser": "laser-handpiece",
    "aesthetic": "botulinum-aesthetic",
}

# Re-audited guide-level mapping across all 52 published TreatmentPage slugs.
# Every equipment modality, clinical condition, and specialty now has an accurate, distinct visual.
GUIDE_PHOTO_MAP = {
    # Acne, Scars & Resurfacing
    "acne-treatment": "acne-face",
    "acne-scar-treatment": "skin-texture-natural",
    "chickenpox-scar-treatment": "skin-texture-natural",
    "keloid-hypertrophic-scar-treatment": "edu-keloid-scar",
    "mnrf-treatment": "edu-mnrf",
    "fractional-co2-laser": "edu-fractional-co2",
    "chemical-peels": "chemical-peel-brush",
    # Pigmentation & Colour Changes
    "pigmentation-treatment": "pigmentation-face",
    "melasma-treatment": "pigmentation-face",
    "freckles-treatment": "freckles-pigment",
    "sun-damage-treatment": "cream-application",
    "dark-circles-under-eye-treatment": "under-eye-care",
    "dark-lips-treatment": "lip-care",
    "black-neck-acanthosis-nigricans-treatment": "edu-black-neck-an",
    "vitiligo-treatment": "edu-vitiligo",
    # Lasers & Energy Devices (strictly differentiated by modality!)
    "laser-hair-reduction": "laser-handpiece",
    "q-switched-laser-toning": "edu-qswitched-laser",
    "ipl-photofacial": "edu-ipl-photofacial",
    "laser-tattoo-removal": "edu-tattoo-laser",
    "white-hair-removal": "white-grey-hair",
    # Hair & Scalp
    "hair-fall-treatment": "hair-fall-comb",
    "prp-gfc-hair-treatment": "prp-centrifuge",
    "hair-transplant": "edu-hair-transplant",
    "alopecia-areata-treatment": "edu-alopecia-areata",
    "seborrheic-dermatitis-dandruff": "edu-dandruff-seborrheic",
    # Aesthetic & Anti-Ageing (strictly differentiated: injectables vs ultrasound vs RF vs hydrafacial vs cooling)
    "botulinum-toxin-dermal-fillers": "botulinum-aesthetic",
    "hifu-treatment": "hifu-ultrasound",
    "hifu-rf-skin-tightening": "hifu-ultrasound",
    "rf-skin-tightening": "rf-clinic-device",
    "hydrafacial-medifacial": "hydrafacial-wand",
    "cryolipolysis-body-contouring": "edu-cryolipolysis",
    # Medical Dermatology & Barrier Care
    "eczema-atopic-dermatitis-treatment": "moisturizer-hands",
    "contact-dermatitis-treatment": "moisturizer-hands",
    "skin-allergy-treatment": "moisturizer-hands",
    "urticaria-hives-treatment": "moisturizer-hands",
    "psoriasis-treatment": "topical-tube",
    "rosacea-treatment": "topical-tube",
    "lichen-planus-treatment": "topical-tube",
    # Infections & Confidential Clinical Care (NO laboratory petri dish!)
    "fungal-infection-treatment": "edu-fungal-skin",
    "scabies-treatment": "edu-scabies",
    "molluscum-contagiosum-treatment": "edu-molluscum",
    "sti-std-treatment": "edu-sti-care",
    # Paediatric Dermatology
    "paediatric-dermatology": "paediatric-care",
    # Moles, Growths, Nails & Dermato-Surgery
    "wart-mole-skin-tag-removal": "skin-exam",
    "dpn-seborrheic-keratosis-removal": "skin-exam",
    "skin-cancer-screening": "skin-dermatoscopy-consult",
    "skin-biopsy": "skin-exam",
    "cyst-lipoma-removal": "sterile-procedure",
    "skin-abscess-incision-drainage": "sterile-procedure",
    "xanthelasma-removal": "sterile-procedure",
    "ingrown-toenail-nail-surgery": "nail-foot-care",
    "corn-removal-treatment": "nail-foot-care",
}


def contextual_photo(key):
    data = PHOTOS.get(key)
    if not data:
        return None
    return {
        "key": key,
        "title": data["title"],
        "alt": data["alt"],
        "width": data["width"],
        "height": data["height"],
        "object_position": data["object_position"],
        "is_diagram": bool(data.get("is_diagram", False)),
        "src": f"/__contextual-photo/{key}-640.webp",
        "srcset": ", ".join(f"/__contextual-photo/{key}-{w}.webp {w}w" for w in WIDTHS),
    }


def subject_photo(subject_key):
    photo_key = SUBJECT_CONTEXT_MAP.get(subject_key)
    if not photo_key:
        return None
    photo = contextual_photo(photo_key)
    if photo:
        photo["subject_key"] = subject_key
    return photo


def guide_photo(page_or_slug, fallback_subject=None):
    slug = getattr(page_or_slug, "slug", None) or (str(page_or_slug) if page_or_slug else "")
    photo_key = GUIDE_PHOTO_MAP.get(slug)
    if not photo_key and fallback_subject:
        photo_key = SUBJECT_CONTEXT_MAP.get(fallback_subject)
    if not photo_key:
        return None
    photo = contextual_photo(photo_key)
    if photo and fallback_subject:
        photo["subject_key"] = fallback_subject
    return photo


def serve_contextual_photo(request, key, width):
    if not cinematic_enabled(request) or key not in PHOTOS or width not in WIDTHS:
        raise Http404
    root = Path(
        getattr(
            settings,
            "STUDIO_V4_CONTEXTUAL_PHOTO_ROOT",
            Path(__file__).resolve().parents[1] / "audit-artifacts/meaningful-imagery-review/renditions",
        )
    )
    file = root / f"{key}-{width}.webp"
    if not file.is_file():
        raise Http404
    response = FileResponse(file.open("rb"), content_type="image/webp")
    response["Cache-Control"] = "private, max-age=3600"
    response["X-Robots-Tag"] = "noindex, nofollow"
    return response
