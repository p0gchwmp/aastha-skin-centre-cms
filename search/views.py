from django.conf import settings
from django.core.paginator import EmptyPage, PageNotAnInteger, Paginator
from django.template.response import TemplateResponse

from wagtail.models import Page
from home.complete_preview import enabled, studio_enabled, studio_v3_enabled, studio_v4_renderer_enabled
from home.local_search import is_held_public_area_page

# To enable logging of search queries for use with the "Promoted search results" module
# <https://docs.wagtail.org/en/stable/reference/contrib/searchpromotions.html>
# uncomment the following line and the lines indicated in the search function
# (after adding wagtail.contrib.search_promotions to INSTALLED_APPS):

# from wagtail.contrib.search_promotions.models import Query


def search(request):
    search_query = request.GET.get("query", None)
    page = request.GET.get("page", 1)
    studio_v4 = studio_v4_renderer_enabled(request)
    hold_areas = studio_v4 or getattr(settings, "HOLD_PUBLIC_AREA_ROUTES", False)

    # Search
    if search_query:
        search_results = [
            result.specific
            for result in Page.objects.live().public().search(search_query)
            if (not hold_areas or not is_held_public_area_page(result, request))
            and not getattr(
                result.specific,
                "hide_from_internal_search",
                False,
            )
        ]

        # To log this query for use with the "Promoted search results" module:

        # query = Query.get(search_query)
        # query.add_hit()

    else:
        search_results = []

    # Pagination
    paginator = Paginator(search_results, 10)
    try:
        search_results = paginator.page(page)
    except PageNotAnInteger:
        search_results = paginator.page(1)
    except EmptyPage:
        search_results = paginator.page(paginator.num_pages)

    response = TemplateResponse(
        request,
        "home/studio_v4/search.html" if studio_v4 else "home/studio_v3/search.html" if studio_v3_enabled(request) else "home/studio/search.html" if studio_enabled(request) else "home/complete/search.html" if enabled(request) else "search/search.html",
        {
            "search_query": search_query,
            "search_results": search_results,
        },
    )
    response["X-Robots-Tag"] = "noindex, follow"
    return response
