"""Three explicitly private visual-production candidates. No clinical/public approval."""
from pathlib import Path
from django.conf import settings
from django.http import FileResponse,Http404
from home.studio_v4_cinematic import enabled as cinematic_enabled
# Published section identifiers, not the first guide's inferred subject.
# Unknown future sections deliberately keep the complete collage.
CATEGORY_THEMES = {
 'treatments': {
  'medical-dermatology': ('medical', ''),
  'acne-scars-and-resurfacing': ('acne', ''),
  'pigmentation-and-laser-treatments': ('laser', 'pigment'),
  'hair-and-scalp-treatments': ('hair', ''),
  'aesthetic-and-anti-ageing': ('aesthetic', ''),
  'minor-procedures-and-dermato-surgery': ('medical', ''),
  'all-guides': ('collection', ''),
 },
 'conditions': {
  'acne-pimples-and-scars': ('acne', ''),
  'pigmentation-and-colour-changes': ('pigment', ''),
  'itching-allergy-and-inflammatory-rashes': ('medical', ''),
  'fungal-and-other-skin-infections': ('medical', ''),
  'hair-scalp-and-unwanted-hair': ('hair', ''),
  'moles-growths-nails-and-minor-procedures': ('medical', ''),
  'scars-texture-and-skin-quality': ('aesthetic', ''),
  'childrens-dermatology': ('medical', ''),
 },
}
# Existing physician/concern shortcuts create these published synthetic sections.
CONCERN_LINK_THEMES = {key:(key,'') for key in ('acne','pigment','hair','medical','laser','aesthetic')}

def category_theme(kind, key):
 from home.studio_v4_cinematic import editorial_image
 theme, companion = CATEGORY_THEMES.get(kind, {}).get(key, CONCERN_LINK_THEMES.get(key, ('collection', '')))
 return {'key': theme, 'companion_key': companion, 'study': editorial_image(theme),
         'companion': editorial_image(companion), 'mapped': key in CATEGORY_THEMES.get(kind, {}) or key in CONCERN_LINK_THEMES}
ASSETS={
 'exhibition':{'title':'The Loom of Light','alt':'Conceptual ivory silk pleats unfolding into dark threads on forest and rose cloth.','width':1942,'height':809,'widths':(320,480,640,960,1280,1600,1920)},
 'discovery':{'title':'A Field of Possibilities','alt':'Original printed collage of wine contours, pigment veils, black filaments, woven paper, mineral planes and plum paper.','width':1086,'height':1448,'widths':(320,480,640,700,800,960)},
 'whiteheads':{'title':'Closed comedone — illustration study','alt':'Unreviewed educational cutaway candidate of a covered follicle with a pale plug. Not a patient image.','width':1448,'height':1086,'widths':(320,480,640,960,1280)},
}
def enabled(request):
 return bool(cinematic_enabled(request) and getattr(settings,'STUDIO_V4_VISUAL_PILOTS',False))
def asset(key):
 data=ASSETS[key]
 return {**data,'src':f'/__visual-pilot/{key}-640.webp','srcset':', '.join(f'/__visual-pilot/{key}-{w}.webp {w}w' for w in data['widths']),'avif_srcset':', '.join(f'/__visual-pilot/{key}-{w}.avif {w}w' for w in data['widths']) if key=='discovery' else '', 'full':f"/__visual-pilot/{key}-{data['widths'][-1]}.webp"}
def serve(request,key,width,extension='webp'):
 if not enabled(request) or key not in ASSETS or width not in ASSETS[key]['widths'] or extension not in {'webp','avif'} or (extension=='avif' and key!='discovery') or (key=='whiteheads' and not getattr(settings,'STUDIO_V4_MEDICAL_ART_REVIEW',False)):raise Http404
 file=Path(settings.STUDIO_V4_VISUAL_PILOT_ROOT)/f'{key}-{width}.{extension}'
 if not file.is_file():raise Http404
 response=FileResponse(file.open('rb'),content_type=f'image/{extension}');response['Cache-Control']='private, max-age=3600';response['X-Robots-Tag']='noindex, nofollow';return response
