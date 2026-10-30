"""Read-only published CMS routes for the isolated V5 review experience."""
from django import template
from home.models import TreatmentPage

register = template.Library()


@register.simple_tag(takes_context=True)
def v5_physician(context):
    """Never attribute a generic homepage image or another doctor to Dr. Langer."""
    return next((doctor for doctor in context.get("active_doctors", ())
                 if doctor.slug == "dr-cheena-langer"), None)

CONCERNS = (
    ("acne", "Acne", "Breakouts, marks or scars?", ("acne-treatment", "acne-scar-treatment")),
    ("pigment", "Pigmentation", "Explore pigmentation guides.", ("pigmentation-treatment", "melasma-treatment")),
    ("hair", "Hair & scalp", "Hair fall or a scalp concern?", ("hair-fall-treatment", "seborrheic-dermatitis-dandruff", "alopecia-areata-treatment")),
    ("medical", "Skin health", "Find medical dermatology information.", ("eczema-treatment", "psoriasis-treatment", "fungal-infection-treatment")),
    ("laser", "Laser care", "Understand the treatment options.", ("laser-hair-reduction", "tattoo-removal")),
    ("aesthetic", "Aesthetic care", "Read about consultation-led options.", ("botulinum-toxin-dermal-fillers", "chemical-peels", "microneedling-radiofrequency-mnrf")),
)


@register.simple_tag
def v5_concerns():
    slugs = {slug for _, _, _, routes in CONCERNS for slug in routes}
    pages = {page.slug: page for page in TreatmentPage.objects.live().public().filter(slug__in=slugs)}
    return [
        {"key": key, "label": label, "question": question,
         "pages": [pages[slug] for slug in routes if slug in pages]}
        for key, label, question, routes in CONCERNS
        if any(slug in pages for slug in routes)
    ]
