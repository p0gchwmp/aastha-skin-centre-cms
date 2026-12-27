"""Private visual-production candidates and category-to-visual mapping. No clinical/public approval."""
from pathlib import Path
from django.conf import settings
from django.http import FileResponse, Http404
from home.studio_v4_cinematic import enabled as cinematic_enabled, editorial_image

# Published section identifiers mapped to (theme/icon key, primary study key, companion study key).
# Unknown future sections deliberately keep the complete collage.
CATEGORY_THEMES = {
    'treatments': {
        'medical-dermatology': ('medical', 'medical', ''),
        'acne-scars-and-resurfacing': ('acne', 'acne', ''),
        'pigmentation-and-laser-treatments': ('laser', 'laser', 'pigment'),
        'hair-and-scalp-treatments': ('hair', 'hair', ''),
        'aesthetic-and-anti-ageing': ('aesthetic', 'aesthetic', ''),
        'minor-procedures-and-dermato-surgery': ('medical', 'cystic', ''),
        'all-guides': ('collection', 'collection', ''),
    },
    'conditions': {
        'acne-pimples-and-scars': ('acne', 'acne', ''),
        'pigmentation-and-colour-changes': ('pigment', 'pigment', ''),
        'itching-allergy-and-inflammatory-rashes': ('medical', 'eczema', ''),
        'fungal-and-other-skin-infections': ('medical', 'eruptions', ''),
        'hair-scalp-and-unwanted-hair': ('hair', 'hair', ''),
        'moles-growths-nails-and-minor-procedures': ('medical', 'cystic', ''),
        'scars-texture-and-skin-quality': ('aesthetic', 'aesthetic', ''),
        'childrens-dermatology': ('medical', 'medical', ''),
    },
}
# Existing physician/concern shortcuts create these published synthetic sections.
CONCERN_LINK_THEMES = {key: (key, key, '') for key in ('acne', 'pigment', 'hair', 'medical', 'laser', 'aesthetic')}

EXTRA_STUDIES = {
    'eczema': {
        'key': 'eczema',
        'title': 'Shelter in the Weather',
        'alt': 'Carved green and blue wind strokes around an ochre rock arch and a quiet clearing.',
        'src': '/__page-artwork/eczema-640.webp',
        'srcset': ', '.join(f'/__page-artwork/eczema-{w}.webp {w}w' for w in (320, 480, 640, 700, 800, 960, 1280)),
        'width': 1448,
        'height': 1086,
    },
    'eruptions': {
        'key': 'eruptions',
        'title': 'Similar Form, Different Material',
        'alt': 'Warm-chalk porcelain fold intertwined with ink-blue woven linen and a narrow ochre fabric edge.',
        'src': '/__eruptions-artwork/640.webp',
        'srcset': ', '.join(f'/__eruptions-artwork/{w}.webp {w}w' for w in (320, 480, 640, 700, 800, 960, 1280)),
        'width': 1536,
        'height': 1024,
    },
    'cystic': {
        'key': 'cystic',
        'title': 'The Narrow Bearing',
        'alt': 'A dark faceted ceramic sculpture balanced on a slender ivory pointed arch.',
        'src': '/__cystic-artwork/640.webp',
        'srcset': ', '.join(f'/__cystic-artwork/{w}.webp {w}w' for w in (320, 480, 640, 700, 800, 960, 1280)),
        'width': 1448,
        'height': 1086,
    },
}


def study_media(key):
    if not key or key == 'collection':
        return None
    if key in EXTRA_STUDIES:
        return dict(EXTRA_STUDIES[key])
    image = editorial_image(key)
    if image:
        return {**image, 'width': 1200, 'height': 1500}
    return None


def category_theme(kind, key):
    theme, study_key, companion = CATEGORY_THEMES.get(kind, {}).get(
        key, CONCERN_LINK_THEMES.get(key, ('collection', 'collection', ''))
    )
    return {
        'key': theme,
        'study_key': study_key,
        'companion_key': companion,
        'study': study_media(study_key),
        'companion': study_media(companion),
        'mapped': key in CATEGORY_THEMES.get(kind, {}) or key in CONCERN_LINK_THEMES,
    }


ASSETS = {
    'exhibition': {
        'title': 'The Loom of Light',
        'alt': 'Ivory silk pleats unfolding into dark threads on forest and rose cloth.',
        'width': 1942,
        'height': 809,
        'widths': (320, 480, 640, 960, 1280, 1600, 1920),
    },
    'discovery': {
        'title': 'A Field of Possibilities',
        'alt': 'Printed collage of wine contours, pigment veils, black filaments, woven paper, mineral planes and plum paper.',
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
