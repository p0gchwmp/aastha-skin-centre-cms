"""Private-review contextual & guide-level illustrative photography delivery.

All assets are licensed illustrative visuals for patient comprehension and website navigation.
They never depict Dr. Cheena Langer, Aastha's clinics, staff, equipment, or patient outcomes.
Served strictly in private-review mode; independent clinical and publication sign-off is required
before public launch.
"""
from pathlib import Path

from django.conf import settings
from django.http import FileResponse, Http404

from home.studio_v4_cinematic import enabled as cinematic_enabled

WIDTHS = (360, 640, 960, 1280)

PHOTOS = {
    "scalp-exam": {
        "title": "Scalp dermatoscopy",
        "alt": "Gloved clinician hands examining dark hair and scalp with a magnifying dermatoscope; illustrative clinical context, not Aastha staff or equipment.",
        "width": 1280,
        "height": 1920,
        "object_position": "50% 38%",
    },
    "skin-exam": {
        "title": "Clinical skin dermatoscopy",
        "alt": "Gloved clinician hands examining skin through a handheld magnifying dermatoscope; illustrative assessment context, not a specific diagnosis.",
        "width": 1280,
        "height": 854,
        "object_position": "50% 45%",
    },
    "moisturizer-hands": {
        "title": "Gentle barrier care",
        "alt": "Hands gently smoothing unbranded moisturizing cream onto skin in natural light; illustrative daily barrier care, not a diagnosis.",
        "width": 1280,
        "height": 1920,
        "object_position": "50% 52%",
    },
    "cream-application": {
        "title": "Daily sun protection and skincare",
        "alt": "Close-up of hands applying unbranded protective skincare cream in warm light; illustrative daily sun-protection and pigmentation skincare context.",
        "width": 1280,
        "height": 1918,
        "object_position": "50% 46%",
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
        "object_position": "50% 50%",
    },
    "hair-brush-care": {
        "title": "Everyday hair care",
        "alt": "Close-up of a hand gently brushing natural dark brown hair; illustrative hair-care context, not a treatment outcome.",
        "width": 1280,
        "height": 878,
        "object_position": "50% 50%",
    },
    "acne-face": {
        "title": "Acne skincare",
        "alt": "Natural portrait of a young woman with cheek acne holding an unbranded white skincare tube; illustrative acne care context, not an Aastha patient.",
        "width": 1280,
        "height": 1920,
        "object_position": "50% 28%",
    },
    "freckles-pigment": {
        "title": "Natural freckles and pigment",
        "alt": "Editorial macro close-up of natural freckles and skin pigment around a closed eye; illustrative pigment context, not a patient result.",
        "width": 1280,
        "height": 853,
        "object_position": "50% 48%",
    },
    "under-eye-care": {
        "title": "Under-eye skincare",
        "alt": "Woman applying soothing under-eye skincare patches in soft natural light; illustrative under-eye care context.",
        "width": 1280,
        "height": 853,
        "object_position": "50% 35%",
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
        "title": "Clinical diode laser care",
        "alt": "Close-up of a clinical diode laser handpiece positioned over skin in warm clinic light; illustrative laser care context, not Aastha equipment.",
        "width": 1280,
        "height": 1920,
        "object_position": "50% 44%",
    },
    "laser-facial-goggles": {
        "title": "Facial laser dermatology",
        "alt": "Clinician in protective eyewear performing a precision facial laser treatment with patient eye shields; illustrative laser dermatology context, not Aastha staff or device.",
        "width": 1280,
        "height": 853,
        "object_position": "55% 38%",
    },
    "laser-ipl-session": {
        "title": "Pulsed-light dermatology session",
        "alt": "Clinician operating a clinical pulsed-light handpiece while patient wears protective eyewear; illustrative light-based care context, not Aastha equipment.",
        "width": 1280,
        "height": 853,
        "object_position": "54% 40%",
    },
    "laser-body-applicator": {
        "title": "Body contouring applicator",
        "alt": "Close-up of a clinical body-contouring light applicator during a session; illustrative procedure context, not Aastha equipment.",
        "width": 1280,
        "height": 1920,
        "object_position": "50% 52%",
    },
    "botulinum-aesthetic": {
        "title": "Facial aesthetic treatment",
        "alt": "Gloved clinician administering a precision facial aesthetic treatment in a calm clinic; illustrative context, not Aastha staff or patient.",
        "width": 1280,
        "height": 1920,
        "object_position": "50% 34%",
    },
    "hifu-ultrasound": {
        "title": "Ultrasound facial tightening",
        "alt": "Gloved clinician gliding an ultrasound facial tightening transducer along the jawline; illustrative HIFU and RF context, not Aastha equipment.",
        "width": 1280,
        "height": 1920,
        "object_position": "50% 36%",
    },
    "hydrafacial-wand": {
        "title": "Clinical hydrafacial treatment",
        "alt": "Gloved clinician performing clinical hydro-dermabrasion facial cleansing with a precision wand; illustrative medifacial context, not Aastha equipment.",
        "width": 1280,
        "height": 1920,
        "object_position": "50% 36%",
    },
    "chemical-peel-brush": {
        "title": "Clinical chemical peel application",
        "alt": "Gloved clinician applying a smooth clinical peel solution with a fine applicator brush; illustrative aesthetic dermatology context.",
        "width": 1280,
        "height": 853,
        "object_position": "52% 38%",
    },
    "fungal-microbiology": {
        "title": "Diagnostic dermatology microbiology",
        "alt": "Gloved clinician hand holding a clean diagnostic microbiology culture dish; illustrative infection-diagnosis context.",
        "width": 1280,
        "height": 853,
        "object_position": "50% 50%",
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
}

# All 6 primary Homepage Atlas & Care Collection themes now map to recognizable subject imagery.
SUBJECT_CONTEXT_MAP = {
    "acne": "acne-face",
    "pigment": "cream-application",
    "hair": "scalp-exam",
    "medical": "moisturizer-hands",
    "laser": "laser-handpiece",
    "aesthetic": "chemical-peel-brush",
}

# Complete guide-level mapping for all 52 published TreatmentPage slugs.
GUIDE_PHOTO_MAP = {
    # Acne, Scars & Resurfacing
    "acne-treatment": "acne-face",
    "acne-scar-treatment": "skin-texture-natural",
    "chickenpox-scar-treatment": "skin-texture-natural",
    "keloid-hypertrophic-scar-treatment": "skin-texture-natural",
    "mnrf-treatment": "hydrafacial-wand",
    "fractional-co2-laser": "laser-facial-goggles",
    "chemical-peels": "chemical-peel-brush",
    # Pigmentation & Colour Changes
    "pigmentation-treatment": "cream-application",
    "melasma-treatment": "cream-application",
    "freckles-treatment": "freckles-pigment",
    "sun-damage-treatment": "cream-application",
    "dark-circles-under-eye-treatment": "under-eye-care",
    "dark-lips-treatment": "lip-care",
    "black-neck-acanthosis-nigricans-treatment": "skin-texture-natural",
    "vitiligo-treatment": "freckles-pigment",
    # Lasers & Energy Devices
    "laser-hair-reduction": "laser-handpiece",
    "q-switched-laser-toning": "laser-facial-goggles",
    "ipl-photofacial": "laser-ipl-session",
    "laser-tattoo-removal": "laser-ipl-session",
    "white-hair-removal": "laser-handpiece",
    # Hair & Scalp
    "hair-fall-treatment": "hair-fall-comb",
    "prp-gfc-hair-treatment": "prp-centrifuge",
    "hair-transplant": "scalp-exam",
    "alopecia-areata-treatment": "scalp-exam",
    "seborrheic-dermatitis-dandruff": "scalp-exam",
    # Aesthetic & Anti-Ageing
    "botulinum-toxin-dermal-fillers": "botulinum-aesthetic",
    "hifu-treatment": "hifu-ultrasound",
    "hifu-rf-skin-tightening": "hifu-ultrasound",
    "rf-skin-tightening": "hifu-ultrasound",
    "hydrafacial-medifacial": "hydrafacial-wand",
    "cryolipolysis-body-contouring": "laser-body-applicator",
    # Medical Dermatology & Barrier Care
    "eczema-atopic-dermatitis-treatment": "moisturizer-hands",
    "contact-dermatitis-treatment": "moisturizer-hands",
    "skin-allergy-treatment": "moisturizer-hands",
    "urticaria-hives-treatment": "moisturizer-hands",
    "psoriasis-treatment": "topical-tube",
    "rosacea-treatment": "topical-tube",
    "lichen-planus-treatment": "topical-tube",
    # Infections & Confidential Clinical Care
    "fungal-infection-treatment": "fungal-microbiology",
    "scabies-treatment": "fungal-microbiology",
    "molluscum-contagiosum-treatment": "fungal-microbiology",
    "sti-std-treatment": "fungal-microbiology",
    # Paediatric Dermatology
    "paediatric-dermatology": "paediatric-care",
    # Moles, Growths, Nails & Dermato-Surgery
    "wart-mole-skin-tag-removal": "skin-exam",
    "dpn-seborrheic-keratosis-removal": "skin-exam",
    "skin-cancer-screening": "skin-exam",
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
