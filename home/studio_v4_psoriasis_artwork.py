"""One nonbiological print study. Inherits private host/feature gates, never Wagtail media."""
from pathlib import Path
from django.conf import settings
from django.http import FileResponse, Http404
from home.studio_v4_page_artwork import enabled as private_artwork_enabled

ROUTE = '/treatments/psoriasis-treatment/'
ORIGINAL = 'G1-intervals-in-blue.png'
ALTERNATIVE_ORIGINAL = 'G2-the-space-between.png'
WIDTHS = (320, 480, 640, 700, 800, 960, 1280, 1536)
PREFIX = '/__psoriasis-artwork/'


def enabled(request):
    return bool(private_artwork_enabled(request) and getattr(settings, 'STUDIO_V4_PSORIASIS_ARTWORK_REVIEW', False))


def artwork_for(context):
    request, page = context.get('request'), context.get('page')
    if not request or not page or not enabled(request):
        return None
    if request.path != ROUTE or page.slug != 'psoriasis-treatment' or context.get('complete_family') != 'treatment':
        return None
    candidate = getattr(settings, 'STUDIO_V4_PSORIASIS_CANDIDATE', 'G1')
    if candidate not in {'G1', 'G2'}:
        return None
    # Opening delivery stays within the print budget; native/full detail is inspection-only.
    limits = {'webp': 960, 'avif': 1280}
    sets = {kind: ', '.join(f'{PREFIX}{w}.{kind} {w}w' for w in WIDTHS if w <= limits[kind]) for kind in ('webp', 'avif')}
    mobile = {kind: ', '.join(f'{PREFIX}{w}.{kind} {w}w' for w in WIDTHS if w <= 800) for kind in sets}
    return {
        'key': 'psoriasis', 'title': 'The Space Between' if candidate == 'G2' else 'Intervals in Blue', 'medium': 'Imagined relief & drypoint print', 'placement': 'cover',
        'width': 1536, 'height': 1024,
        'sizes': '(max-width: 700px) calc(100vw - 44px), (max-width: 1100px) calc(100vw - 88px), (max-width: 1440px) calc(100vw - 88px), 1352px',
        'alt': ('One broad irregular midnight-indigo form with three unequal chalk-paper openings, open notches and selective curved engraved marks.' if candidate == 'G2' else 'Deep-indigo rectangular ink strokes crossing a tall off-centre band, with fine engraved lines and open intervals on warm chalk paper.'),
        'context': 'An imagined print generated as conceptual editorial art. These ink marks do not depict psoriasis, skin, anatomy, disease activity or treatment effects. Clinical-context and commercial-rights review are pending.',
        'src': PREFIX + '640.webp', 'srcset': sets['webp'], 'mobile_srcset': mobile['webp'],
        'avif_srcset': sets['avif'], 'mobile_avif_srcset': mobile['avif'],
        'preload_type': 'image/avif', 'preload_srcset': sets['avif'], 'mobile_preload_srcset': mobile['avif'],
        'full': PREFIX + '1536.webp', 'original_url': PREFIX + 'original.png',
    }


def serve(request, width=None, extension='webp'):
    if not enabled(request) or (width is not None and width not in WIDTHS) or extension not in {'webp', 'avif'}:
        raise Http404
    root = Path(settings.STUDIO_V4_PSORIASIS_ARTWORK_ROOT)
    candidate = getattr(settings, 'STUDIO_V4_PSORIASIS_CANDIDATE', 'G1')
    if candidate not in {'G1', 'G2'}:
        raise Http404
    original = ALTERNATIVE_ORIGINAL if candidate == 'G2' else ORIGINAL
    file = root / 'originals' / original if width is None else root / 'renditions' / f'psoriasis-{width}.{extension}'
    if not file.is_file():
        raise Http404
    response = FileResponse(file.open('rb'), content_type='image/png' if width is None else 'image/' + extension)
    response['Cache-Control'] = 'private, max-age=3600'
    response['X-Robots-Tag'] = 'noindex, nofollow'
    return response
