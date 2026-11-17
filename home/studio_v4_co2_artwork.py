"""One private conceptual sculpture; published clinical material remains separate."""
from pathlib import Path
from django.conf import settings
from django.http import FileResponse, Http404
from home.studio_v4_page_artwork import enabled as private_artwork_enabled

ROUTE = '/treatments/fractional-co2-laser/'
ORIGINAL = 'H1-a-considered-surface.png'
WIDTHS = (320, 480, 640, 700, 800, 960, 1122)
PREFIX = '/__co2-artwork/'


def enabled(request):
    return bool(private_artwork_enabled(request) and getattr(settings, 'STUDIO_V4_CO2_ARTWORK_REVIEW', False))


def artwork_for(context):
    request, page = context.get('request'), context.get('page')
    if not request or not page or not enabled(request):
        return None
    if request.path != ROUTE or page.slug != 'fractional-co2-laser' or context.get('complete_family') != 'treatment':
        return None
    sets = {kind: ', '.join(f'{PREFIX}{w}.{kind} {w}w' for w in WIDTHS) for kind in ('webp', 'avif')}
    mobile = {kind: ', '.join(f'{PREFIX}{w}.{kind} {w}w' for w in WIDTHS if w <= 800) for kind in sets}
    return {
        'key': 'co2', 'title': 'A Considered Surface', 'medium': 'Imagined hand-carved mineral sculpture', 'placement': 'cover',
        'width': 1122, 'height': 1402,
        'sizes': '(max-width: 700px) calc(100vw - 44px), (max-width: 1100px) calc(100vw - 88px), 46vw',
        'alt': 'A single pale mineral form with three broad unequal rounded terraces, a rough diagonal shoulder and its complete grounded base.',
        'context': 'An imagined sculpture generated as conceptual editorial art. It is not a real laser, device, procedure, skin structure or treatment result, and does not explain how treatment works. Clinical-context and commercial-rights review are pending.',
        'src': PREFIX + '640.webp', 'srcset': sets['webp'], 'mobile_srcset': mobile['webp'],
        'avif_srcset': sets['avif'], 'mobile_avif_srcset': mobile['avif'],
        'preload_type': 'image/avif', 'preload_srcset': sets['avif'], 'mobile_preload_srcset': mobile['avif'],
        'full': PREFIX + '1122.webp', 'original_url': PREFIX + 'original.png',
    }


def serve(request, width=None, extension='webp'):
    if not enabled(request) or (width is not None and width not in WIDTHS) or extension not in {'webp', 'avif'}:
        raise Http404
    root = Path(settings.STUDIO_V4_CO2_ARTWORK_ROOT)
    file = root / 'originals' / ORIGINAL if width is None else root / 'renditions' / f'co2-{width}.{extension}'
    if not file.is_file():
        raise Http404
    response = FileResponse(file.open('rb'), content_type='image/png' if width is None else 'image/' + extension)
    response['Cache-Control'] = 'private, max-age=3600'
    response['X-Robots-Tag'] = 'noindex, nofollow'
    return response
