"""Explicit loopback-only complete-experience workbench; never a public rollout."""
import os
from django.conf import settings

def enabled(request):
    host=request.get_host().split(':',1)[0].lower()
    allowed = {"complete"}
    if getattr(settings, "RICHNESS_LOCAL_REVIEW", False):
        allowed.add("richness")
    return bool(getattr(settings,'COMPLETE_LOCAL_REVIEW',False)
                and host in {'127.0.0.1','localhost','testserver'}
                and os.environ.get('AASTHA_EDITORIAL_V37','').lower() in {'1','true','yes','on'}
                and request.GET.get("prototype", getattr(settings, "COMPLETE_DEFAULT_VARIANT", "complete")) in allowed
                and not request.path.startswith('/admin/'))


def richness_enabled(request):
    return (
        getattr(settings, "RICHNESS_LOCAL_REVIEW", False)
        and request.GET.get("prototype", getattr(settings, "COMPLETE_DEFAULT_VARIANT", "complete")) == "richness"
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

def page_enabled(request,page):
    return enabled(request) and family(page) in getattr(settings,'COMPLETE_PAGE_FAMILIES',())
