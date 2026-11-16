"""Four explicitly local conceptual studies; no asset is public or medically approved."""
from pathlib import Path

from django.conf import settings
from django.http import FileResponse, Http404

from home.studio_v4_cinematic import enabled as cinematic_enabled

WIDTHS = (320, 480, 640, 700, 800, 960, 1280, 1448)
AVIF_STUDIES = {'eczema', 'oily-acne'}
STUDIES = {
    'eczema': {
        'route': '/treatments/eczema-atopic-dermatitis-treatment/', 'family': 'treatment',
        'title': 'Shelter in the Weather', 'original': 'A-shelter-in-the-weather.png',
        'medium': 'Relief-print landscape', 'placement': 'cover',
        'alt': 'Carved green and blue wind strokes around an ochre rock arch and a quiet clearing.',
        'context': 'Shelter and changing weather, imagined as a landscape. This is a visual metaphor, not a depiction or explanation of eczema.',
        'sizes': '(max-width: 700px) calc(100vw - 44px), (max-width: 1100px) 54vw, 54vw',
    },
    'laser-hair': {
        'route': '/treatments/laser-hair-reduction/', 'family': 'treatment',
        'title': 'Measured Light', 'original': 'B-measured-light.png',
        'medium': 'Sculptural still life', 'placement': 'cover',
        'alt': 'Charcoal metal fins and a translucent vermilion resin arc on a dark petrol-blue ground.',
        'context': 'An imagined gallery sculpture about precision. It is not a medical device, laser beam or illustration of how treatment works.',
        'sizes': '(max-width: 700px) calc(100vw - 44px), (max-width: 1100px) 48vw, 46vw',
    },
    'oily-acne': {
        'route': '/blog/oily-skin-and-acne/', 'family': 'article',
        'title': 'Surface and Rhythm', 'original': 'C-surface-and-rhythm.png',
        'medium': 'Aquatint & monotype study', 'placement': 'cover',
        'alt': 'A large black tide of etched concentric currents crossing ochre and oxblood ink fields.',
        'context': 'An imagined print about surface and rhythm. It does not represent sebum, pores, acne lesions or a treatment outcome.',
        'sizes': '(max-width: 700px) calc(100vw - 44px), (max-width: 1100px) 56vw, 56vw',
    },
    'post-acne': {
        # Creative Director decision, 17 November: archive the asset; hold this placement.
        'placement_enabled': False,
        'route': '/blog/post-acne-dark-marks/', 'family': 'article',
        'title': 'The Colour That Remains', 'original': 'D-the-colour-that-remains.png',
        'medium': 'Pigment contact-print study', 'placement': 'band',
        'alt': 'Translucent elliptical contact traces in an aubergine and copper pigment exposure.',
        'context': 'Colour residue as an editorial metaphor. This is not skin, a bruise, an anatomical explanation or evidence of marks fading.',
        'sizes': '(max-width: 700px) calc(100vw - 44px), 70vw',
    },
}


def enabled(request):
    return bool(cinematic_enabled(request) and getattr(settings, 'STUDIO_V4_PAGE_ARTWORK_REVIEW', False))


def artwork_for(context):
    request, page = context.get('request'), context.get('page')
    if not enabled(request) or not page:
        return None
    for key, study in STUDIES.items():
        if not study.get('placement_enabled', True):
            continue
        if (request.path == study['route'] and page.slug == study['route'].strip('/').split('/')[-1]
                and context.get('complete_family') == study['family']):
            return asset(key)
    return None


def asset(key):
    mobile_widths = tuple(w for w in WIDTHS if w <= 800)
    srcset = ', '.join(f'/__page-artwork/{key}-{w}.webp {w}w' for w in WIDTHS)
    mobile_srcset = ', '.join(f'/__page-artwork/{key}-{w}.webp {w}w' for w in mobile_widths)
    avif = ', '.join(f'/__page-artwork/{key}-{w}.avif {w}w' for w in WIDTHS) if key in AVIF_STUDIES else ''
    mobile_avif = ', '.join(f'/__page-artwork/{key}-{w}.avif {w}w' for w in mobile_widths) if key in AVIF_STUDIES else ''
    return {
        **STUDIES[key], 'key': key, 'width': 1448, 'height': 1086,
        'src': f'/__page-artwork/{key}-640.webp',
        'srcset': srcset, 'mobile_srcset': mobile_srcset,
        'avif_srcset': avif, 'mobile_avif_srcset': mobile_avif,
        'preload_type': 'image/avif' if avif else 'image/webp',
        'preload_srcset': avif or srcset, 'mobile_preload_srcset': mobile_avif or mobile_srcset,
        'full': f'/__page-artwork/{key}-1448.webp',
        'original_url': f'/__page-artwork/{key}/original.png',
    }


def serve(request, key, width=None, extension='webp'):
    if (not enabled(request) or key not in STUDIES or (width is not None and width not in WIDTHS)
            or extension not in {'webp', 'avif'} or (extension == 'avif' and key not in AVIF_STUDIES)):
        raise Http404
    root = Path(settings.STUDIO_V4_PAGE_ARTWORK_ROOT)
    file = root / ('originals' if width is None else 'renditions') / (
        STUDIES[key]['original'] if width is None else f'{key}-{width}.{extension}')
    if not file.is_file():
        raise Http404
    response = FileResponse(file.open('rb'), content_type='image/png' if width is None else f'image/{extension}')
    response['Cache-Control'] = 'private, max-age=3600'
    response['X-Robots-Tag'] = 'noindex, nofollow'
    return response
