"""Published destinations for the local Care Edition's four editorial sheets."""
from django import template
from wagtail.models import Page

register = template.Library()


@register.simple_tag
def care_folios():
    specs = (
        ("A concern", "Understand your skin.", "acne-treatment", "skin-texture"),
        ("Your dermatologist", "Meet Dr. Langer.", "dr-cheena-langer", None),
        ("The journal", "Read a little closer.", "oily-skin-and-acne", None),
        ("A visit", "Find us in Jammu.", "locations", None),
    )
    pages = {page.slug: page.specific for page in Page.objects.live().public().filter(
        slug__in=[spec[2] for spec in specs]
    )}
    return [
        {
            "label": label, "title": title, "page": pages[slug], "image": image,
            "excerpt": getattr(pages[slug], "introduction", "").partition(". ")[0].rstrip("."),
        }
        for label, title, slug, image in specs if slug in pages
    ]
