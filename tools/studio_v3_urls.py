from django.urls import path
from django.shortcuts import render
from django.http import Http404
from home.complete_preview import studio_v3_enabled
from aastha_cms.urls import urlpatterns as site_patterns
def creative_lab(request):
    if not studio_v3_enabled(request): raise Http404
    response=render(request,'home/studio_v3/lab.html')
    response['X-Robots-Tag']='noindex, nofollow'
    return response
urlpatterns=[path('creative-lab/',creative_lab),*site_patterns]

handler404='home.views.page_not_found'
