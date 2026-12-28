"""One private conceptual publication plate; no diagnostic comparison or public media."""
from pathlib import Path
from django.conf import settings
from django.http import FileResponse,Http404
from home.studio_v4_page_artwork import enabled as private_artwork_enabled

ROUTE='/blog/acne-like-eruptions/'
ORIGINAL='F1-similar-form-different-material.png'
REFINED_ORIGINAL='F2-refined-composition.png'
WIDTHS=(320,480,640,700,800,960,1280,1536)
PREFIX='/__eruptions-artwork/'


def enabled(request):
    return bool(private_artwork_enabled(request) and getattr(settings,'STUDIO_V4_ERUPTIONS_ARTWORK_REVIEW',False))


def artwork_for(context):
    request,page=context.get('request'),context.get('page')
    if not request or not page or not enabled(request):return None
    if request.path!=ROUTE or page.slug!='acne-like-eruptions' or context.get('complete_family')!='article':return None
    candidate=getattr(settings,'STUDIO_V4_ERUPTIONS_CANDIDATE','F1')
    if candidate not in {'F1','F2'}:return None
    sets={kind:', '.join(f'{PREFIX}{w}.{kind} {w}w'for w in WIDTHS)for kind in ('webp','avif')}
    mobile={kind:', '.join(f'{PREFIX}{w}.{kind} {w}w'for w in WIDTHS if w<=800)for kind in sets}
    return {'key':'eruptions','candidate':candidate,'title':'Similar Form, Different Material','medium':'Imagined porcelain & linen still life','placement':'cover',
            'width':1536,'height':1024,'sizes':'(max-width: 700px) calc(100vw - 44px), (max-width: 1100px) calc(100vw - 88px), (max-width: 1440px) calc(100vw - 332px), 1108px',
            'alt':'An angular warm-chalk porcelain fold intertwined with ink-blue woven linen and a narrow ochre fabric edge.',
            'context':'One imagined porcelain-and-linen scene, generated as conceptual editorial art. Neither material stands for a diagnosis. It is not a medical comparison, a patient image or a treatment result. Clinical-context review is pending.',
            'src':PREFIX+'640.webp','srcset':sets['webp'],'mobile_srcset':mobile['webp'],'avif_srcset':sets['avif'],'mobile_avif_srcset':mobile['avif'],
            'preload_type':'image/avif','preload_srcset':sets['avif'],'mobile_preload_srcset':mobile['avif'],'full':PREFIX+'1536.webp','original_url':PREFIX+'original.png'}


def serve(request,width=None,extension='webp'):
    if not enabled(request) or (width is not None and width not in WIDTHS) or extension not in {'webp','avif'}:raise Http404
    raw_root=getattr(settings,'STUDIO_V4_ERUPTIONS_ARTWORK_ROOT',None)
    if not raw_root:raise Http404
    root=Path(raw_root)
    candidate=getattr(settings,'STUDIO_V4_ERUPTIONS_CANDIDATE','F1')
    if candidate not in {'F1','F2'}:raise Http404
    original=REFINED_ORIGINAL if candidate=='F2'else ORIGINAL
    file=root/'originals'/original if width is None else root/'renditions'/f'eruptions-{width}.{extension}'
    if not file.is_file():raise Http404
    response=FileResponse(file.open('rb'),content_type='image/png'if width is None else'image/'+extension)
    response['Cache-Control']='private, max-age=3600';response['X-Robots-Tag']='noindex, nofollow'
    return response
