"""Read-only visual projections; owner-confirmed slots override stale display fields."""
from django import template
register=template.Library()
@register.filter
def v3_doctor_slot(clinic):
    return {'karan-nagar':'11:00 AM–3:00 PM','paloura':'6:00 PM–8:00 PM'}.get(clinic.slug,'Confirm with reception')


@register.simple_tag
def v3_art_for(slug):
    import hashlib
    names=['reading-study','question-study','fold-study']
    return 'images/studio-v3/'+names[hashlib.sha256(str(slug).encode()).digest()[0]%3]+'.svg'
