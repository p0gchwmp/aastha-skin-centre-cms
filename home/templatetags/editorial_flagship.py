"""Published, read-only content for the loopback flagship workbench."""
from django import template
from home.models import BlogPage, TreatmentPage

register = template.Library()


@register.filter
def flagship_title(value):
    """Short reading labels; the destination retains its complete CMS title."""
    return str(value).removesuffix(" in Jammu").split(":", 1)[0]

CONCERNS = (
    ("acne", "Acne & scars", "Breakouts, marks, or a change in texture?", "skin-texture", ("acne-treatment", "acne-scar-treatment")),
    ("pigment", "Pigmentation", "Explore pigmentation and melasma information.", "skin-daylight", ("pigmentation-treatment", "melasma-treatment")),
    ("hair", "Hair & scalp", "Explore hair fall, dandruff and alopecia areata guides.", "hair-texture", ("hair-fall-treatment", "seborrheic-dermatitis-dandruff", "alopecia-areata-treatment")),
    ("medical", "Skin health", "Find information about common medical skin concerns.", "skin-texture", ("eczema-atopic-dermatitis-treatment", "psoriasis-treatment", "fungal-infection-treatment")),
    ("laser", "Laser care", "Read about laser options before requesting an assessment.", "skin-daylight", ("laser-hair-reduction", "laser-tattoo-removal")),
    ("aesthetic", "Aesthetic care", "Explore consultation-led procedural care.", "skin-texture", ("botulinum-toxin-dermal-fillers", "chemical-peels", "mnrf-treatment")),
)

CARE = (
    ("Understand", "Start with what has actually been happening.", "Symptoms, duration, previous medicines, skincare, medical history and relevant triggers are reviewed before treatment is chosen.", "skin-daylight"),
    ("Examine", "Similar-looking concerns can have different causes.", "Clinical examination helps establish the likely condition. Investigations may be considered when they could change diagnosis or management.", "skin-texture"),
    ("Explain", "Understand the options before agreeing to one.", "The likely diagnosis, alternatives, limitations, expected course and relevant aftercare are discussed in clear language.", "skin-daylight"),
    ("Plan", "One concern does not mean one identical package.", "Skin or hair type, medical history, priorities, tolerability and acceptable downtime all influence treatment planning.", "hair-texture"),
    ("Review", "Good care changes when the response changes.", "When follow-up is needed, progress and tolerability are reassessed so treatment can be continued, adjusted or simplified.", "skin-texture"),
)


@register.simple_tag(takes_context=True)
def flagship_content(context):
    pages = {p.slug: p for p in TreatmentPage.objects.live().public()}
    articles = {p.slug: p for p in BlogPage.objects.live().public()}
    concerns = [
        {"key": key, "label": label, "intro": intro, "image": image,
         "pages": [pages[s] for s in slugs if s in pages]}
        for key, label, intro, image, slugs in CONCERNS
        if any(s in pages for s in slugs)
    ]
    exhibition_specs = (
        ("Skin, in detail.", "Acne & scar care", "skin-texture", ("acne-treatment", "acne-scar-treatment", "mnrf-treatment")),
        ("A question of pigment.", "Pigmentation pathways", "skin-daylight", ("pigmentation-treatment", "melasma-treatment", "chemical-peels")),
        ("Hair has a history.", "Hair restoration", "hair-texture", ("hair-fall-treatment", "prp-gfc-hair-treatment", "hair-transplant")),
        ("Light, with an indication.", "Laser dermatology", None, ("laser-hair-reduction", "fractional-co2-laser", "laser-tattoo-removal")),
        ("Assessment comes first.", "Medical skin care", None, ("eczema-atopic-dermatitis-treatment", "psoriasis-treatment", "fungal-infection-treatment")),
    )
    exhibitions = [{"title": title, "label": label, "image": image,
                    "pages": [pages[s] for s in slugs if s in pages]}
                   for title, label, image, slugs in exhibition_specs
                   if any(s in pages for s in slugs)]
    medical = ("acne-treatment", "eczema-atopic-dermatitis-treatment", "psoriasis-treatment", "fungal-infection-treatment", "vitiligo-treatment", "hair-fall-treatment")
    procedural = ("laser-hair-reduction", "acne-scar-treatment", "chemical-peels", "botulinum-toxin-dermal-fillers", "hair-transplant")
    journal = [articles[s] for s in ("oily-skin-and-acne", "post-acne-dark-marks", "blackheads") if s in articles]
    if not journal:
        journal = list(articles.values())[:3]
    result = {"concerns": concerns, "exhibitions": exhibitions,
            "clinics": [c for c in context.get("clinic_locations", ())
                        if c.slug in {"karan-nagar", "paloura"}],
            "medical": [pages[s] for s in medical if s in pages],
            "procedural": [pages[s] for s in procedural if s in pages],
            "journal": journal,
            "care": [{"label": a, "title": b, "text": c, "image": d} for a, b, c, d in CARE]}
    if context.get('flagship_rich_enabled') or context.get('studio_v4_release'):
        from .editorial_rich import enrich
        enrich(result)
    if context.get('complete_home_enabled'):
        from .editorial_complete import enrich_home
        enrich_home(result)
    return result
