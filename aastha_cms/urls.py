from django.conf import settings
from django.urls import include, path, re_path
from django.views.static import serve as serve_media

from wagtail.admin import urls as wagtailadmin_urls
from wagtail import urls as wagtail_urls
from wagtail.contrib.sitemaps.views import sitemap
from wagtail.documents import urls as wagtaildocs_urls

from search import views as search_views
from home import views as home_views
from home.studio_v4_cinematic import serve_candidate
from home.studio_v4_contextual_media import serve_contextual_photo
from home.studio_v4_derma_dew import serve_derma_dew_index
from home.studio_v4_dew_ai import serve_derma_dew_chat, serve_derma_dew_health
from home.studio_v4_routing import serve_derma_dew_route_clinic
from home.studio_v4_speech import (
    serve_derma_dew_speech_asr,
    serve_derma_dew_speech_capabilities,
    serve_derma_dew_speech_tts,
)
from home.studio_v4_insights import record_aggregate_metric_view
from home.studio_v4_reception import submit_appointment_request
from home.studio_v4_staff_feedback import submit_staff_feedback
from home.studio_v4_visual_pilots import serve as serve_visual_pilot
from home.studio_v4_page_artwork import serve as serve_page_artwork
from home.studio_v4_cystic_artwork import serve as serve_cystic_artwork
from home.studio_v4_eruptions_artwork import serve as serve_eruptions_artwork
from home.studio_v4_psoriasis_artwork import serve as serve_psoriasis_artwork
from home.studio_v4_co2_artwork import serve as serve_co2_artwork

handler404 = home_views.page_not_found

urlpatterns = [
    path("__co2-artwork/<int:width>.webp", serve_co2_artwork),
    path("__co2-artwork/<int:width>.avif", serve_co2_artwork, {"extension": "avif"}),
    path("__co2-artwork/original.png", serve_co2_artwork),
    path("__psoriasis-artwork/<int:width>.webp", serve_psoriasis_artwork),
    path("__psoriasis-artwork/<int:width>.avif", serve_psoriasis_artwork, {"extension": "avif"}),
    path("__psoriasis-artwork/original.png", serve_psoriasis_artwork),
    path("__eruptions-artwork/<int:width>.webp", serve_eruptions_artwork),
    path("__eruptions-artwork/<int:width>.avif", serve_eruptions_artwork, {"extension": "avif"}),
    path("__eruptions-artwork/original.png", serve_eruptions_artwork),
    path("__cystic-artwork/<int:width>.webp", serve_cystic_artwork),
    path("__cystic-artwork/<int:width>.avif", serve_cystic_artwork, {"extension": "avif"}),
    path("__cystic-artwork/original.png", serve_cystic_artwork),
    path("__page-artwork/<slug:key>-<int:width>.webp", serve_page_artwork),
    path("__page-artwork/<slug:key>-<int:width>.avif", serve_page_artwork, {"extension": "avif"}),
    path("__page-artwork/<slug:key>/original.png", serve_page_artwork),
    path("__visual-pilot/<slug:key>-<int:width>.webp", serve_visual_pilot),
    path("__visual-pilot/<slug:key>-<int:width>.avif", serve_visual_pilot, {"extension": "avif"}),
    path("__cinematic-review/<slug:key>-<int:width>.webp", serve_candidate),
    path("__contextual-photo/<slug:key>-<int:width>.webp", serve_contextual_photo),
    path("__derma-dew/index.json", serve_derma_dew_index),
    path("__derma-dew/chat/", serve_derma_dew_chat),
    path("__derma-dew/health/", serve_derma_dew_health),
    path("__derma-dew/route-clinic/", serve_derma_dew_route_clinic),
    path("__derma-dew/speech/capabilities/", serve_derma_dew_speech_capabilities),
    path("__derma-dew/speech/asr/", serve_derma_dew_speech_asr),
    path("__derma-dew/speech/tts/", serve_derma_dew_speech_tts),
    path("__appointment-request/submit/", submit_appointment_request),
    path("__staff-review/feedback/", submit_staff_feedback),
    path("__metrics/aggregate/", record_aggregate_metric_view),
    path("healthz/", home_views.healthz, name="healthz"),
    path("favicon.ico", home_views.favicon, name="favicon"),
    path("admin/", include(wagtailadmin_urls)),
    path("documents/", include(wagtaildocs_urls)),
    path("search/", search_views.search, name="search"),
    path("sitemap.xml", sitemap, name="sitemap"),
    path("robots.txt", home_views.robots_txt, name="robots"),
    re_path(
        r"^media/(?P<path>.*)$",
        serve_media,
        {"document_root": settings.MEDIA_ROOT},
    ),
]


if settings.DEBUG:
    from django.conf.urls.static import static
    from django.contrib.staticfiles.urls import staticfiles_urlpatterns

    # Serve static and media files from development server
    urlpatterns += staticfiles_urlpatterns()
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

urlpatterns = urlpatterns + [
    # For anything not caught by a more specific rule above, hand over to
    # Wagtail's page serving mechanism. This should be the last pattern in
    # the list:
    path("", include(wagtail_urls)),
    # Alternatively, if you want Wagtail pages to be served from a subpath
    # of your site, rather than the site root:
    #    path("pages/", include(wagtail_urls)),
]
