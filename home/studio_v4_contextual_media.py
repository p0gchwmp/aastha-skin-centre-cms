"""Private-review photography-first contextual & guide-level clinical/editorial imagery.

Priority order implemented in Phase 4.1:
1. Licensed clinical photography (Wikimedia Commons CC-BY / CC-BY-SA / Public Domain).
2. Licensed editorial & clinical stock photography (Pexels).
3. Generated illustrative clinical imagery ONLY where no satisfactory licensed photo existed,
   explicitly tracked in sources.json and pending clinical review by Dr. Cheena Langer.

All assets are illustrative visuals for navigation and patient comprehension. They never depict
Dr. Cheena Langer, Aastha's clinics, staff, actual Aastha equipment, or real patient outcomes.
Previously created educational SVG diagrams (edu-*) remain preserved in the archive for
optional supplementary article use only and are never used in primary navigation or hero slots.
Served strictly in private-review mode; clinical and publication sign-off is required before
public launch.
"""
from pathlib import Path

from django.conf import settings
from django.http import FileResponse, Http404
from django.templatetags.static import static

from home.studio_v4_cinematic import enabled as cinematic_enabled

DEFAULT_CONTEXTUAL_PHOTO_DIR = (
    Path(__file__).resolve().parents[1] / "tools/studio_v4_contextual_static/images/studio-v4-contextual"
)


def contextual_photos_enabled(request=None):
    """True when hosted contextual photos are explicitly enabled via env flag OR in loopback review."""
    if request and request.path.startswith("/admin/"):
        return False
    if getattr(settings, "STUDIO_V4_CONTEXTUAL_PHOTOS", False):
        return True
    return bool(cinematic_enabled(request))

WIDTHS = (360, 640, 960, 1280)

PHOTOS = {
    # --- Phase 4.1 Verified Clinical & Editorial Photography (Pexels + Wikimedia Commons) ---
    "acne-cheek-macro": {
        "title": "Active facial acne",
        "alt": "Close-up of cheek skin with visible active acne blemishes and redness; illustrative acne dermatology context, not an Aastha patient.",
        "width": 1280,
        "height": 960,
        "object_position": "50% 50%",
    },
    "mnrf-microneedling": {
        "title": "Clinical microneedling RF procedure",
        "alt": "Gloved clinician performing a clinical facial microneedling procedure; illustrative MNRF and scar-resurfacing context, not Aastha staff or equipment.",
        "width": 1280,
        "height": 960,
        "object_position": "52% 48%",
    },
    "co2-laser-handpiece": {
        "title": "Fractional CO2 laser handpiece",
        "alt": "Gloved clinician holding a precision fractional CO2 laser resurfacing handpiece in clinical lighting; illustrative CO2 laser resurfacing context, not Aastha staff or device.",
        "width": 1280,
        "height": 960,
        "object_position": "48% 50%",
    },
    "tattoo-laser-clinic": {
        "title": "Clinical laser tattoo removal",
        "alt": "Gloved clinician performing a clinical Q-switched laser tattoo removal session with aiming beam; illustrative laser tattoo removal context, not Aastha staff or device.",
        "width": 1280,
        "height": 720,
        "object_position": "50% 48%",
    },
    "vitiligo-hands": {
        "title": "Vitiligo depigmentation",
        "alt": "Close-up of bilateral hands showing characteristic depigmented vitiligo skin patches; illustrative clinical vitiligo context, not an Aastha patient.",
        "width": 1280,
        "height": 908,
        "object_position": "50% 52%",
    },
    "fungal-tinea-arm": {
        "title": "Annular fungal skin infection (tinea)",
        "alt": "Non-identifiable clinical close-up of classic annular ring-shaped tinea corporis (fungal skin infection) on the forearm; illustrative dermatology context, not an Aastha patient.",
        "width": 1280,
        "height": 960,
        "object_position": "50% 48%",
    },
    "scabies-arm-rash": {
        "title": "Scabies papular skin rash",
        "alt": "Non-identifiable clinical close-up of small itchy papular skin rash on the forearm characteristic of scabies; illustrative dermatology context, not an Aastha patient.",
        "width": 1280,
        "height": 857,
        "object_position": "50% 50%",
    },
    "molluscum-papules": {
        "title": "Molluscum contagiosum papules",
        "alt": "Clinical macro photograph of smooth dome-shaped umbilicated molluscum contagiosum skin bumps; illustrative dermatology context, not an Aastha patient.",
        "width": 1280,
        "height": 944,
        "object_position": "50% 48%",
    },
    "confidential-consult": {
        "title": "Confidential dermatology consultation",
        "alt": "Private, calm one-on-one medical consultation in an office setting; illustrative confidential clinical consultation context, not Aastha staff or patient.",
        "width": 1280,
        "height": 854,
        "object_position": "50% 45%",
    },
    "clinic-dermatology-prep": {
        "title": "Targeted clinical skin biopsy & procedure",
        "alt": "Gloved clinician in white coat preparing a targeted clinical skin procedure in a calm clinic; illustrative skin biopsy and procedural context, not Aastha staff or equipment.",
        "width": 1280,
        "height": 854,
        "object_position": "48% 42%",
    },
    "hair-transplant-clinic": {
        "title": "Clinical hair transplant procedure",
        "alt": "Gloved clinical hair restoration specialists using a precision follicular implanter during a hair transplant procedure; illustrative hair transplant context, not Aastha staff or clinic.",
        "width": 1280,
        "height": 758,
        "object_position": "50% 52%",
    },
    "alopecia-areata-scalp": {
        "title": "Alopecia areata localized scalp patch",
        "alt": "Close-up of a smooth localized round patch of hair loss on dark scalp hair characteristic of alopecia areata; illustrative clinical context, not an Aastha patient.",
        "width": 1280,
        "height": 960,
        "object_position": "48% 36%",
    },
    "dandruff-hair-macro": {
        "title": "Scalp flaking and dandruff",
        "alt": "Close-up macro photograph of visible white dandruff flakes on dark hair; illustrative seborrheic dermatitis and dandruff context.",
        "width": 1280,
        "height": 960,
        "object_position": "52% 50%",
    },
    "acanthosis-neck": {
        "title": "Acanthosis nigricans neck folds",
        "alt": "Non-identifiable clinical close-up of darkened, velvety thickened skin folds on the neck characteristic of acanthosis nigricans; illustrative clinical context, not an Aastha patient.",
        "width": 1280,
        "height": 960,
        "object_position": "50% 50%",
    },
    "eczema-arm-clinical": {
        "title": "Atopic dermatitis & eczema",
        "alt": "Non-identifiable close-up of dry, red, eczematous skin on the inner arm characteristic of atopic dermatitis; illustrative clinical context, not an Aastha patient.",
        "width": 1280,
        "height": 1095,
        "object_position": "50% 50%",
    },
    "contact-dermatitis-skin": {
        "title": "Allergic contact dermatitis",
        "alt": "Non-identifiable clinical close-up of localized scaly allergic contact dermatitis on skin; illustrative dermatology context, not an Aastha patient.",
        "width": 1280,
        "height": 924,
        "object_position": "50% 50%",
    },
    "urticaria-hives-skin": {
        "title": "Urticaria and hives wheals",
        "alt": "Non-identifiable clinical close-up of raised erythematous skin wheals characteristic of urticaria (hives); illustrative clinical context, not an Aastha patient.",
        "width": 1280,
        "height": 1084,
        "object_position": "50% 50%",
    },
    "sun-damage-lentigo": {
        "title": "Sun damage and solar lentigines",
        "alt": "Non-identifiable close-up of sun-induced pigment spots (solar lentigines) on the back of the hand; illustrative sun-damage context, not an Aastha patient.",
        "width": 1280,
        "height": 1132,
        "object_position": "52% 48%",
    },
    "xanthelasma-eyelid": {
        "title": "Periorbital xanthelasma",
        "alt": "Clinical close-up of characteristic yellowish periorbital xanthelasma plaques near closed eyelids; illustrative dermatology context, not an Aastha patient.",
        "width": 1280,
        "height": 811,
        "object_position": "50% 50%",
    },
    "corn-foot-clinical": {
        "title": "Plantar and toe corns",
        "alt": "Clinical dermatology close-up of thickened plantar and toe corns on foot skin; illustrative corn assessment context, not an Aastha patient.",
        "width": 1280,
        "height": 960,
        "object_position": "50% 48%",
    },
    # --- Phase 4.1 Generated Illustrative Gap Visuals (Only where no satisfactory licensed photo existed) ---
    "ipl-photofacial-clinic": {
        "title": "Clinical IPL photofacial treatment",
        "alt": "Illustrative clinical scene showing a gloved practitioner applying an IPL photofacial handpiece over cooling gel with patient wearing protective laser eyewear; generated illustrative visual, not Aastha staff, equipment, or patient.",
        "width": 1280,
        "height": 960,
        "object_position": "50% 46%",
    },
    "cryolipolysis-clinic": {
        "title": "Non-invasive cryolipolysis body contouring",
        "alt": "Illustrative clinical scene showing a non-invasive cryolipolysis cooling applicator placed over a protective gel pad on a draped flank; generated illustrative visual, not Aastha staff, equipment, or patient.",
        "width": 1280,
        "height": 960,
        "object_position": "50% 48%",
    },
    "keloid-scar-clinical": {
        "title": "Keloid and hypertrophic scar",
        "alt": "Illustrative clinical close-up showing a smooth raised keloid scar on upper shoulder skin; generated illustrative visual, not an Aastha patient or treatment result.",
        "width": 1280,
        "height": 960,
        "object_position": "50% 48%",
    },
    "acne-scars-clinical": {
        "title": "Atrophic post-acne scars",
        "alt": "Illustrative dermatology close-up showing indented atrophic post-acne scars on cheek skin; generated illustrative visual, not an Aastha patient or treatment result.",
        "width": 1280,
        "height": 960,
        "object_position": "50% 48%",
    },
    "psoriasis-elbow-clinical": {
        "title": "Plaque psoriasis on elbow",
        "alt": "Illustrative dermatology close-up showing a well-demarcated scaly erythematous psoriasis plaque on the outer elbow; generated illustrative visual, not an Aastha patient.",
        "width": 1280,
        "height": 960,
        "object_position": "52% 52%",
    },
    "rosacea-cheek-clinical": {
        "title": "Facial rosacea redness",
        "alt": "Illustrative dermatology close-up showing mild-to-moderate central facial redness and flushing characteristic of rosacea; generated illustrative visual, not an Aastha patient.",
        "width": 1280,
        "height": 960,
        "object_position": "52% 44%",
    },
    "lichen-planus-wrist-clinical": {
        "title": "Cutaneous lichen planus on wrist",
        "alt": "Illustrative dermatology close-up showing flat-topped violaceous papules characteristic of cutaneous lichen planus on the inner wrist; generated illustrative visual, not an Aastha patient.",
        "width": 1280,
        "height": 960,
        "object_position": "52% 52%",
    },
    "melasma-cheek-clinical": {
        "title": "Malar melasma hyperpigmentation",
        "alt": "Illustrative dermatology close-up showing symmetrical brownish malar melasma pigmentation across the cheekbone; generated illustrative visual, not an Aastha patient.",
        "width": 1280,
        "height": 960,
        "object_position": "52% 50%",
    },
    # --- Retained Verified Pexels Clinical & Contextual Photography ---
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
        "title": "Facial pigmentation skincare",
        "alt": "Close-up portrait of a woman applying skincare serum to her cheek in warm natural light; illustrative facial pigmentation care context, not an Aastha patient.",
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
        "title": "Archived skincare portrait",
        "alt": "Archived skincare portrait superseded in Phase 4.1 by acne-cheek-macro.",
        "width": 1280,
        "height": 1920,
        "object_position": "50% 42%",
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
        "title": "Facial laser dermatology & toning",
        "alt": "Clinician in protective eyewear performing a precision facial laser treatment with patient eye shields; illustrative Q-switched laser dermatology context, not Aastha staff or device.",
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
    # --- Archived Supplementary Educational Diagrams (Preserved in archive; NOT used in primary slots) ---
    "edu-mnrf": {"title": "Archived MNRF diagram", "alt": "Archived supplementary MNRF educational diagram.", "width": 1280, "height": 960, "object_position": "50% 50%", "is_diagram": True, "archived_supplementary": True},
    "edu-fractional-co2": {"title": "Archived Fractional CO2 diagram", "alt": "Archived supplementary fractional CO2 educational diagram.", "width": 1280, "height": 960, "object_position": "50% 50%", "is_diagram": True, "archived_supplementary": True},
    "edu-qswitched-laser": {"title": "Archived Q-switched diagram", "alt": "Archived supplementary Q-switched laser educational diagram.", "width": 1280, "height": 960, "object_position": "50% 50%", "is_diagram": True, "archived_supplementary": True},
    "edu-ipl-photofacial": {"title": "Archived IPL diagram", "alt": "Archived supplementary IPL educational diagram.", "width": 1280, "height": 960, "object_position": "50% 50%", "is_diagram": True, "archived_supplementary": True},
    "edu-tattoo-laser": {"title": "Archived laser tattoo diagram", "alt": "Archived supplementary tattoo laser educational diagram.", "width": 1280, "height": 960, "object_position": "50% 50%", "is_diagram": True, "archived_supplementary": True},
    "edu-cryolipolysis": {"title": "Archived cryolipolysis diagram", "alt": "Archived supplementary cryolipolysis educational diagram.", "width": 1280, "height": 960, "object_position": "50% 50%", "is_diagram": True, "archived_supplementary": True},
    "edu-vitiligo": {"title": "Archived vitiligo diagram", "alt": "Archived supplementary vitiligo educational diagram.", "width": 1280, "height": 960, "object_position": "50% 50%", "is_diagram": True, "archived_supplementary": True},
    "edu-fungal-skin": {"title": "Archived fungal diagram", "alt": "Archived supplementary fungal skin educational diagram.", "width": 1280, "height": 960, "object_position": "50% 50%", "is_diagram": True, "archived_supplementary": True},
    "edu-scabies": {"title": "Archived scabies diagram", "alt": "Archived supplementary scabies educational diagram.", "width": 1280, "height": 960, "object_position": "50% 50%", "is_diagram": True, "archived_supplementary": True},
    "edu-molluscum": {"title": "Archived molluscum diagram", "alt": "Archived supplementary molluscum educational diagram.", "width": 1280, "height": 960, "object_position": "50% 50%", "is_diagram": True, "archived_supplementary": True},
    "edu-sti-care": {"title": "Archived STI care diagram", "alt": "Archived supplementary confidential consultation graphic.", "width": 1280, "height": 960, "object_position": "50% 50%", "is_diagram": True, "archived_supplementary": True},
    "edu-keloid-scar": {"title": "Archived keloid diagram", "alt": "Archived supplementary keloid scar educational diagram.", "width": 1280, "height": 960, "object_position": "50% 50%", "is_diagram": True, "archived_supplementary": True},
    "edu-hair-transplant": {"title": "Archived hair transplant diagram", "alt": "Archived supplementary hair transplant educational diagram.", "width": 1280, "height": 960, "object_position": "50% 50%", "is_diagram": True, "archived_supplementary": True},
    "edu-alopecia-areata": {"title": "Archived alopecia areata diagram", "alt": "Archived supplementary alopecia areata educational diagram.", "width": 1280, "height": 960, "object_position": "50% 50%", "is_diagram": True, "archived_supplementary": True},
    "edu-dandruff-seborrheic": {"title": "Archived dandruff diagram", "alt": "Archived supplementary dandruff educational diagram.", "width": 1280, "height": 960, "object_position": "50% 50%", "is_diagram": True, "archived_supplementary": True},
    "edu-black-neck-an": {"title": "Archived acanthosis diagram", "alt": "Archived supplementary acanthosis nigricans educational diagram.", "width": 1280, "height": 960, "object_position": "50% 50%", "is_diagram": True, "archived_supplementary": True},
}

# Primary Homepage Atlas & Care Collection theme mapping (Phase 4.1 photography-first).
SUBJECT_CONTEXT_MAP = {
    "acne": "acne-cheek-macro",
    "pigment": "melasma-cheek-clinical",
    "hair": "hair-fall-comb",
    "medical": "eczema-arm-clinical",
    "laser": "laser-handpiece",
    "aesthetic": "botulinum-aesthetic",
}

# Phase 4.1 Photography-first guide-level mapping across all 52 published TreatmentPage slugs.
# Zero textbook-style diagrams in primary slots; every condition and device modality is visually distinct.
GUIDE_PHOTO_MAP = {
    # Acne, Scars & Resurfacing
    "acne-treatment": "acne-cheek-macro",
    "acne-scar-treatment": "acne-scars-clinical",
    "chickenpox-scar-treatment": "acne-scars-clinical",
    "keloid-hypertrophic-scar-treatment": "keloid-scar-clinical",
    "mnrf-treatment": "mnrf-microneedling",
    "fractional-co2-laser": "co2-laser-handpiece",
    "chemical-peels": "chemical-peel-brush",
    # Pigmentation & Colour Changes
    "pigmentation-treatment": "pigmentation-face",
    "melasma-treatment": "melasma-cheek-clinical",
    "freckles-treatment": "freckles-pigment",
    "sun-damage-treatment": "sun-damage-lentigo",
    "dark-circles-under-eye-treatment": "under-eye-care",
    "dark-lips-treatment": "lip-care",
    "black-neck-acanthosis-nigricans-treatment": "acanthosis-neck",
    "vitiligo-treatment": "vitiligo-hands",
    # Lasers & Energy Devices (every modality accurately differentiated)
    "laser-hair-reduction": "laser-handpiece",
    "q-switched-laser-toning": "laser-facial-goggles",
    "ipl-photofacial": "ipl-photofacial-clinic",
    "laser-tattoo-removal": "tattoo-laser-clinic",
    "white-hair-removal": "white-grey-hair",
    # Hair & Scalp
    "hair-fall-treatment": "hair-fall-comb",
    "prp-gfc-hair-treatment": "prp-centrifuge",
    "hair-transplant": "hair-transplant-clinic",
    "alopecia-areata-treatment": "alopecia-areata-scalp",
    "seborrheic-dermatitis-dandruff": "dandruff-hair-macro",
    # Aesthetic & Anti-Ageing
    "botulinum-toxin-dermal-fillers": "botulinum-aesthetic",
    "hifu-treatment": "hifu-ultrasound",
    "hifu-rf-skin-tightening": "hifu-ultrasound",
    "rf-skin-tightening": "rf-clinic-device",
    "hydrafacial-medifacial": "hydrafacial-wand",
    "cryolipolysis-body-contouring": "cryolipolysis-clinic",
    # Medical Dermatology & Inflammatory Skin Conditions
    "eczema-atopic-dermatitis-treatment": "eczema-arm-clinical",
    "contact-dermatitis-treatment": "contact-dermatitis-skin",
    "skin-allergy-treatment": "moisturizer-hands",
    "urticaria-hives-treatment": "urticaria-hives-skin",
    "psoriasis-treatment": "psoriasis-elbow-clinical",
    "rosacea-treatment": "rosacea-cheek-clinical",
    "lichen-planus-treatment": "lichen-planus-wrist-clinical",
    # Infections & Confidential Clinical Care
    "fungal-infection-treatment": "fungal-tinea-arm",
    "scabies-treatment": "scabies-arm-rash",
    "molluscum-contagiosum-treatment": "molluscum-papules",
    "sti-std-treatment": "confidential-consult",
    # Paediatric Dermatology
    "paediatric-dermatology": "paediatric-care",
    # Moles, Growths, Nails & Dermato-Surgery
    "wart-mole-skin-tag-removal": "skin-exam",
    "dpn-seborrheic-keratosis-removal": "skin-exam",
    "skin-cancer-screening": "skin-dermatoscopy-consult",
    "skin-biopsy": "clinic-dermatology-prep",
    "cyst-lipoma-removal": "sterile-procedure",
    "skin-abscess-incision-drainage": "sterile-procedure",
    "xanthelasma-removal": "xanthelasma-eyelid",
    "ingrown-toenail-nail-surgery": "nail-foot-care",
    "corn-removal-treatment": "corn-foot-clinical",
    # Skin Journal Featured Articles (accurate subject matching on /blog/ & homepage #skin-journal)
    "oily-skin-and-acne": "acne-cheek-macro",
    "post-acne-dark-marks": "pigmentation-face",
    "post-acne-red-marks": "acne-scars-clinical",
    "melasma-triggers-and-sun-protection": "melasma-cheek-clinical",
    "laser-hair-reduction-what-to-expect": "laser-handpiece",
    "hair-fall-causes-and-when-to-see-a-dermatologist": "hair-fall-comb",
    "fungal-infections-and-steroid-creams": "fungal-tinea-arm",
}


def contextual_photo(key):
    data = PHOTOS.get(key)
    if not data:
        return None
    use_static = bool(getattr(settings, "STUDIO_V4_CONTEXTUAL_PHOTOS", False))
    if use_static:
        src = static(f"images/studio-v4-contextual/{key}-640.webp")
        srcset = ", ".join(
            f"{static(f'images/studio-v4-contextual/{key}-{w}.webp')} {w}w" for w in WIDTHS
        )
    else:
        src = f"/__contextual-photo/{key}-640.webp"
        srcset = ", ".join(f"/__contextual-photo/{key}-{w}.webp {w}w" for w in WIDTHS)
    return {
        "key": key,
        "title": data["title"],
        "alt": data["alt"],
        "width": data["width"],
        "height": data["height"],
        "object_position": data["object_position"],
        "is_diagram": bool(data.get("is_diagram", False)),
        "src": src,
        "srcset": srcset,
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
    if not contextual_photos_enabled(request) or key not in PHOTOS or width not in WIDTHS:
        raise Http404
    configured = getattr(settings, "STUDIO_V4_CONTEXTUAL_PHOTO_ROOT", None)
    candidates = [
        Path(configured) if configured else None,
        DEFAULT_CONTEXTUAL_PHOTO_DIR,
        Path(__file__).resolve().parents[1] / "audit-artifacts/meaningful-imagery-review/renditions",
    ]
    file = None
    for root in candidates:
        if root is not None:
            cand = root / f"{key}-{width}.webp"
            if cand.is_file():
                file = cand
                break
    if file is None:
        raise Http404
    response = FileResponse(file.open("rb"), content_type="image/webp")
    response["Cache-Control"] = "private, max-age=3600"
    response["X-Robots-Tag"] = "noindex, nofollow"
    return response
