"""Explicit loopback-only complete-experience workbench; never a public rollout."""
import os
from django.conf import settings

def selected_variant(request):
    default = getattr(settings, "COMPLETE_DEFAULT_VARIANT", "complete")
    if request.path == "/" and getattr(settings, "CARE_DEFAULT_HOME", False):
        default = "care"
    return request.GET.get("prototype", default)

def enabled(request):
    host=request.get_host().split(':',1)[0].lower()
    allowed = {"complete"}
    if getattr(settings, "STUDIO_LOCAL_REVIEW", False):
        allowed.add("studio")
        if getattr(settings,"STUDIO_V3_LOCAL_REVIEW",False): allowed.add("studio-v2")
        if getattr(settings,"STUDIO_V4_LOCAL_REVIEW",False): allowed.add("studio-v3")
    if getattr(settings, "RICHNESS_LOCAL_REVIEW", False):
        allowed.add("richness")
    if getattr(settings, "CARE_LOCAL_REVIEW", False):
        allowed.add("care")
    return bool(getattr(settings,'COMPLETE_LOCAL_REVIEW',False)
                and host in {'127.0.0.1','localhost','testserver'}
                and os.environ.get('AASTHA_EDITORIAL_V37','').lower() in {'1','true','yes','on'}
                and selected_variant(request) in allowed
                and not request.path.startswith('/admin/'))


def richness_enabled(request):
    return (
        getattr(settings, "RICHNESS_LOCAL_REVIEW", False)
        and selected_variant(request) in {"richness", "care"}
        and enabled(request)
    )

def care_enabled(request):
    return (
        getattr(settings, "CARE_LOCAL_REVIEW", False)
        and request.path == "/"
        and selected_variant(request) == "care"
        and enabled(request)
    )

def family(page):
    kind=page.__class__.__name__
    if kind=='HomePage':return 'home'
    if kind=='DoctorPage':return 'doctor'
    if kind in {'TreatmentPage','ConditionPage'}:return 'treatment'
    if kind=='BlogPage':return 'article'
    if kind=='ClinicPage':return 'location'
    if kind=='ContentIndexPage':
        return {'blog':'journal','locations':'locations','areas':'utility'}.get(page.slug,'directory')
    if page.slug=='book-appointment':return 'booking'
    if page.slug=='contact':return 'contact'
    if page.slug=='about':return 'about'
    return 'utility'

def studio_enabled(request):
    return bool(getattr(settings,'STUDIO_LOCAL_REVIEW',False)
                and request.GET.get('prototype',getattr(settings,'COMPLETE_DEFAULT_VARIANT','')) in ({'studio','studio-v2','studio-v3'} if getattr(settings,'STUDIO_V4_LOCAL_REVIEW',False) else {'studio','studio-v2'} if getattr(settings,'STUDIO_V3_LOCAL_REVIEW',False) else {'studio'})
                and enabled(request))

def studio_v4_release_enabled():
    return getattr(settings, "STUDIO_V4_RELEASE", False)


def studio_v4_renderer_enabled(request):
    return studio_v4_release_enabled() or studio_v4_enabled(request)


def page_enabled(request,page):
    if studio_v4_release_enabled():
        return family(page) != 'home'
    return enabled(request) and family(page) in getattr(settings,'COMPLETE_PAGE_FAMILIES',())


def studio_v3_enabled(request):
    return bool(getattr(settings,'STUDIO_V3_LOCAL_REVIEW',False) and studio_enabled(request) and selected_variant(request) != 'studio-v2')


def studio_v4_enabled(request):
    return bool(getattr(settings,'STUDIO_V4_LOCAL_REVIEW',False) and studio_v3_enabled(request) and selected_variant(request) != 'studio-v3')


def studio_v4_clinical_results_review_enabled(request):
    """Clinic-supplied files lack a publication record usable by V4."""
    return bool(
        request
        and not studio_v4_release_enabled()
        and getattr(settings, "STUDIO_V4_CLINICAL_RESULTS_REVIEW", False)
        and request.GET.get("clinical-results-review") == "1"
        and studio_v4_enabled(request)
    )
