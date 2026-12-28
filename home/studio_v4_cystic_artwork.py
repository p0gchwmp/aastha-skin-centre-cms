"""One private, default-off editorial plate; never medical explanation or public media."""
from pathlib import Path

from django.conf import settings
from django.http import FileResponse, Http404

from home.studio_v4_page_artwork import WIDTHS, enabled as page_artwork_enabled

ROUTE = '/blog/cystic-acne/'
ORIGINAL = 'E-weight-and-space.png'
ALTERNATIVE = 'E2-the-narrow-bearing.png'
PREFIX = '/__cystic-artwork/'


def enabled(request):
    return bool(page_artwork_enabled(request) and getattr(settings, 'STUDIO_V4_CYSTIC_ARTWORK_REVIEW', False))


def artwork_for(context):
    request, page = context.get('request'), context.get('page')
    if not request or not page or not enabled(request):
        return None
    if request.path != ROUTE or page.slug != 'cystic-acne' or context.get('complete_family') != 'article':
        return None
    sets = {kind: ', '.join(f'{PREFIX}{w}.{kind} {w}w' for w in WIDTHS) for kind in ('webp', 'avif')}
    mobile = {kind: ', '.join(f'{PREFIX}{w}.{kind} {w}w' for w in WIDTHS if w <= 800) for kind in sets}
    candidate = getattr(settings, 'STUDIO_V4_CYSTIC_CANDIDATE', 'E1')
    layout = getattr(settings, 'STUDIO_V4_CYSTIC_LAYOUT', 'A')
    if candidate not in {'E1', 'E2'} or layout not in {'A', 'B'}:
        return None
    return {
        'key': 'cystic', 'title': 'Weight and Space', 'medium': 'Imagined ceramic still life',
        'placement': 'cover', 'width': 1448, 'height': 1086,
        'alt': 'An asymmetrical charcoal ceramic slab supported by a complete chalk-coloured plinth, casting a deep green shadow.',
        'context': 'An imagined ceramic still life, generated as conceptual editorial artwork. It does not represent a cyst, acne depth, a treatment mechanism or a clinical result. Medical-context review is pending.',
        'sizes': '(max-width: 700px) calc(100vw - 44px), (max-width: 1100px) calc(100vw - 88px), (max-width: 1440px) calc(100vw - 372px), 1068px',
        'src': PREFIX + '640.webp', 'srcset': sets['webp'], 'mobile_srcset': mobile['webp'],
        'avif_srcset': sets['avif'], 'mobile_avif_srcset': mobile['avif'],
        'preload_type': 'image/avif', 'preload_srcset': sets['avif'], 'mobile_preload_srcset': mobile['avif'],
        'full': PREFIX + '1448.webp', 'original_url': PREFIX + 'original.png',
        'candidate': candidate, 'layout': layout,
        **({'title': 'The Narrow Bearing · E2',
            'alt': 'A faceted charcoal mass spans a large angular opening, with a slender ivory pointed arch meeting its underside and the ground.'} if candidate == 'E2' else {}),
        **({'sizes': '(max-width: 700px) calc(100vw - 44px), (max-width: 1100px) calc(100vw - 88px), 50vw'} if layout == 'B' else {}),
    }


def serve(request, width=None, extension='webp'):
    if not enabled(request) or (width is not None and width not in WIDTHS) or extension not in {'webp', 'avif'}:
        raise Http404
    raw_root = getattr(settings, 'STUDIO_V4_CYSTIC_ARTWORK_ROOT', None)
    if not raw_root:
        raise Http404
    root = Path(raw_root)
    candidate = getattr(settings, 'STUDIO_V4_CYSTIC_CANDIDATE', 'E1')
    if candidate not in {'E1', 'E2'}:
        raise Http404
    original = ALTERNATIVE if candidate == 'E2' else ORIGINAL
    file = root / 'originals' / original if width is None else root / 'renditions' / f'cystic-{width}.{extension}'
    if not file.is_file():
        raise Http404
    response = FileResponse(file.open('rb'), content_type='image/png' if width is None else f'image/{extension}')
    response['Cache-Control'] = 'private, max-age=3600'
    response['X-Robots-Tag'] = 'noindex, nofollow'
    return response
