"""Private visual-production archive and meaningful contextual category-to-media mapping."""
from pathlib import Path
from django.conf import settings
from django.http import FileResponse, Http404
from home.studio_v4_cinematic import enabled as cinematic_enabled
from home.studio_v4_contextual_media import contextual_photo

# Published section identifiers mapped to (theme/icon key, contextual photo key, companion key).
# Every primary clinical category now uses recognizable, licensed illustrative photography.
CATEGORY_THEMES = {
    'treatments': {
        'medical-dermatology': ('medical', 'eczema-arm-clinical', ''),
        'acne-scars-and-resurfacing': ('acne', 'acne-scars-clinical', ''),
        'pigmentation-and-laser-treatments': ('laser', 'laser-facial-goggles', ''),
        'hair-and-scalp-treatments': ('hair', 'scalp-exam', ''),
        'aesthetic-and-anti-ageing': ('aesthetic', 'botulinum-aesthetic', ''),
        'minor-procedures-and-dermato-surgery': ('medical', 'skin-exam', ''),
        'all-guides': ('collection', 'editorial-botanical-serum', ''),
    },
    'conditions': {
        'acne-pimples-and-scars': ('acne', 'acne-cheek-macro', ''),
        'pigmentation-and-colour-changes': ('pigment', 'melasma-cheek-clinical', ''),
        'itching-allergy-and-inflammatory-rashes': ('medical', 'eczema-arm-clinical', ''),
        'fungal-and-other-skin-infections': ('medical', 'skin-dermatoscopy-consult', ''),
        'hair-scalp-and-unwanted-hair': ('hair', 'hair-fall-comb', ''),
        'moles-growths-nails-and-minor-procedures': ('medical', 'skin-exam', ''),
        'scars-texture-and-skin-quality': ('aesthetic', 'acne-scars-clinical', ''),
        'childrens-dermatology': ('medical', 'paediatric-care', ''),
    },
}
# Existing physician/concern shortcuts create these published synthetic sections.
CONCERN_LINK_THEMES = {
    'acne': ('acne', 'acne-cheek-macro', ''),
    'pigment': ('pigment', 'melasma-cheek-clinical', ''),
    'hair': ('hair', 'hair-fall-comb', ''),
    'medical': ('medical', 'eczema-arm-clinical', ''),
    'laser': ('laser', 'laser-handpiece', ''),
    'aesthetic': ('aesthetic', 'botulinum-aesthetic', ''),
}

# Fallback notes only when private-review contextual media is disabled.
ICON_PLATE_NOTES = {
    'fungal-and-other-skin-infections': {
        'kicker': 'Diagnosis-led clinical care',
        'note': 'Accurate identification before antifungal or targeted treatment.',
    },
    'childrens-dermatology': {
        'kicker': 'Family consultation',
        'note': 'Gentle, age-appropriate skin, hair and scalp guidance.',
    },
}


def study_media(key):
    if not key or key == 'collection':
        return None
    return contextual_photo(key)


def category_theme(kind, key):
    theme, study_key, companion = CATEGORY_THEMES.get(kind, {}).get(
        key, CONCERN_LINK_THEMES.get(key, ('collection', None, ''))
    )
    return {
        'key': theme,
        'study_key': study_key or '',
        'companion_key': companion,
        'study': study_media(study_key),
        'companion': study_media(companion),
        'icon_plate': ICON_PLATE_NOTES.get(key),
        'mapped': key in CATEGORY_THEMES.get(kind, {}) or key in CONCERN_LINK_THEMES,
    }


ASSETS = {
    'exhibition': {
        'title': 'The Loom of Light',
        'alt': '',
        'width': 1942,
        'height': 809,
        'widths': (320, 480, 640, 960, 1280, 1600, 1920),
    },
    'discovery': {
        'title': 'A Field of Possibilities',
        'alt': '',
        'width': 1086,
        'height': 1448,
        'widths': (320, 480, 640, 700, 800, 960),
    },
    'whiteheads': {
        'title': 'Closed comedone — illustration study',
        'alt': 'Unreviewed educational cutaway candidate of a covered follicle with a pale plug. Not a patient image.',
        'width': 1448,
        'height': 1086,
        'widths': (320, 480, 640, 960, 1280),
    },
}


def enabled(request):
    return bool(cinematic_enabled(request) and getattr(settings, 'STUDIO_V4_VISUAL_PILOTS', False))


def asset(key):
    data = ASSETS[key]
    return {
        **data,
        'src': f'/__visual-pilot/{key}-640.webp',
        'srcset': ', '.join(f'/__visual-pilot/{key}-{w}.webp {w}w' for w in data['widths']),
        'avif_srcset': ', '.join(f'/__visual-pilot/{key}-{w}.avif {w}w' for w in data['widths']) if key == 'discovery' else '',
        'full': f"/__visual-pilot/{key}-{data['widths'][-1]}.webp",
    }


def serve(request, key, width, extension='webp'):
    if (
        not enabled(request)
        or key not in ASSETS
        or width not in ASSETS[key]['widths']
        or extension not in {'webp', 'avif'}
        or (extension == 'avif' and key != 'discovery')
        or (key == 'whiteheads' and not getattr(settings, 'STUDIO_V4_MEDICAL_ART_REVIEW', False))
    ):
        raise Http404
    file = Path(settings.STUDIO_V4_VISUAL_PILOT_ROOT) / f'{key}-{width}.{extension}'
    if not file.is_file():
        raise Http404
    response = FileResponse(file.open('rb'), content_type=f'image/{extension}')
    response['Cache-Control'] = 'private, max-age=3600'
    response['X-Robots-Tag'] = 'noindex, nofollow'
    return response
