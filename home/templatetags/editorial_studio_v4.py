"""Read-only editorial scene metadata. Never diagnostic or a CMS write path."""
from django import template
from django.templatetags.static import static
from bs4 import BeautifulSoup
from home.doctor_media import doctor_media_records
from home.templatetags.editorial_flagship import flagship_title, CONCERNS
from home.models import TreatmentPage, BlogPage
from home.studio_v4_photo_specs import SCREEN_RENDITIONS, STUDIO_PHOTOS

register = template.Library()


@register.simple_tag(takes_context=True)
def v11_reading_room(context):
    from home.studio_v4_reading_room import reading_room
    return reading_room(context)

JOURNAL = {
    'oily-skin-and-acne': ('Oily skin', 'skin-daylight', 'photo', 'pigment'),
    'post-acne-dark-marks': ('Dark marks', 'skin-texture', 'cut', 'medical'),
    'post-acne-red-marks': ('Red marks', 'skin-hand', 'cut', 'acne'),
    'blackheads': ('Blackheads', 'skin-hand', 'photo', 'acne'),
    'whiteheads': ('Whiteheads', '', 'type', 'aesthetic'),
    'acne-papules': ('Papules', '', 'type', 'medical'),
    'acne-pustules': ('Pustules', '', 'type', 'acne'),
    'acne-nodules': ('Nodules', 'skin-daylight', 'cut', 'pigment'),
    'cystic-acne': ('Cystic acne', 'notebook-study', 'photo', 'laser'),
    'acne-like-eruptions': ('Acne-like', '', 'type', 'hair'),
}
PHOTO_FRAMES = {
    'guide': ((360, 640, 960), {'skin-hand', 'skin-daylight', 'skin-texture', 'cotton-detail', 'comb-study', 'notebook-study'}),
    'journal': ((400, 640, 960, 1280), {'skin-hand', 'skin-daylight', 'notebook-study'}),
    'journal-cut': ((360, 720), {'skin-hand', 'skin-daylight', 'skin-texture'}),
}
# These existing treatment permalinks open with a condition and its assessment.
# Their editorial presentation can differ without cloning the Wagtail page.
CONDITION_GUIDES = {
    'acne-treatment', 'alopecia-areata-treatment', 'contact-dermatitis-treatment',
    'eczema-atopic-dermatitis-treatment', 'fungal-infection-treatment',
    'lichen-planus-treatment', 'melasma-treatment', 'molluscum-contagiosum-treatment',
    'psoriasis-treatment', 'rosacea-treatment', 'scabies-treatment',
    'seborrheic-dermatitis-dandruff', 'skin-allergy-treatment',
    'urticaria-hives-treatment', 'vitiligo-treatment',
}


@register.simple_tag
def v4_photo_renditions(photo, frame):
    widths, photos = PHOTO_FRAMES[frame]
    if photo not in photos:
        return ''
    return ', '.join(
        f"{static(f'images/studio-v4-renditions/{photo}-{frame}-{width}.webp')} {width}w"
        for width in widths
    )


@register.simple_tag
def v4_screen_photo(photo, frame):
    if frame not in SCREEN_RENDITIONS:
        return None
    _, widths, photos = SCREEN_RENDITIONS[frame]
    if photo not in photos:
        return None
    prefix = f"images/studio-v4-renditions/{photo}-{frame}"
    height = 1600 if photo in STUDIO_PHOTOS else (
        854 if photo in {"cotton-detail", "hair-ritual", "sun-care"} else 1920
    )
    return {
        "src": static(f"{prefix}-400.webp") if frame == "screen" else "",
        "srcset": ", ".join(f"{static(f'{prefix}-{width}.webp')} {width}w" for width in widths),
        "width": 1280,
        "height": height,
    }


@register.simple_tag
def v4_doctor_work(page):
    """Select dated work from the existing public profile source record."""
    if getattr(page, 'slug', '') != 'dr-cheena-langer':
        return []
    records = [{
        'date': '2024',
        'label': 'DERMACON conference programme',
        'title': 'Melasma: recent advances',
        'url': 'https://dermacon2024hyderabad.com/assets/images/Full_Programme_DERMACON2024.pdf',
        'kind_icon': 'chapters',
    }]
    for item in doctor_media_records():
        if item['kind'] == 'International lecture' and item.get('secondary_url'):
            records.append({**item, 'url': item['secondary_url'], 'label': 'Conference talk · Speaker', 'kind_icon': 'chapters'})
        elif item['kind'] == 'Peer-reviewed publication':
            records.append({**item, 'label': 'Peer-reviewed case report · Co-author', 'kind_icon': 'book'})
        elif item['kind'] == 'Authored article' and not any(
            record.get('kind') == 'Authored article' for record in records
        ):
            records.append({**item, 'label': 'Patient education article · Author', 'kind_icon': 'journal-fold'})
    return records


@register.simple_tag
def v4_subject_keys():
    return ('acne', 'pigment', 'hair', 'medical', 'laser', 'aesthetic')


@register.simple_tag
def v4_topic(page):
    slug = str(getattr(page, 'slug', page))
    title = flagship_title(getattr(page, 'title', slug.replace('-', ' ')))
    key, photo = 'medical', 'skin-texture'
    for terms, category, image in [
        (('laser-hair-reduction',), 'laser', 'cotton-detail'),
        (('hair', 'scalp', 'dandruff', 'alopecia'), 'hair', 'comb-study'),
        (('pigment', 'melasma', 'vitiligo', 'sun'), 'pigment', 'skin-daylight'),
        (('acne', 'scar', 'blackhead', 'whitehead'), 'acne', 'skin-hand'),
        (('laser', 'ipl', 'q-switched'), 'laser', 'cotton-detail'),
        (('peel', 'botulinum', 'filler', 'mnrf', 'micro'), 'aesthetic', 'skin-daylight'),
    ]:
        if any(term in slug for term in terms):
            key, photo = category, image
            break
    word, mode = title, 'photo'
    if slug in JOURNAL:
        word, photo, mode, key = JOURNAL[slug]
    path = ('images/studio/' + photo + '-640.webp') if photo in {'comb-study', 'notebook-study', 'hair-light', 'skin-fold', 'water-study', 'sun-study'} else ('images/flagship/' + photo + '-480.webp')
    return {'key': key, 'photo': photo, 'word': word, 'title': title,
            'mode': mode, 'image_url': static(path) if photo else '',
            'is_condition': page.__class__.__name__ == 'ConditionPage' or (
                isinstance(page, TreatmentPage) and slug in CONDITION_GUIDES
            ),
            'is_article': page.__class__.__name__ == 'BlogPage',
            'caption': 'Illustrative editorial study; not a patient, procedure or treatment result.'}


@register.simple_tag
def v18_guide_edition(topic):
    """Choose a reading composition from the existing subject metadata."""
    if topic['is_article']:
        return 'journal'
    if topic['is_condition']:
        return 'condition'
    if topic['key'] in {'laser', 'aesthetic'}:
        return 'procedure'
    if topic['key'] in {'acne', 'hair', 'pigment'}:
        return 'study'
    return 'reference'


@register.simple_tag
def v4_reading_opening(toc, topic):
    """Surface real guide sections without synthesizing clinical copy."""
    if not toc:
        return []
    if topic['is_article'] or topic['is_condition']:
        return toc[:3]
    priority = ('suitab', 'expect', 'risk', 'recover', 'aftercare', 'safety', 'faq')
    sections = [item for item in toc if any(term in item['title'].casefold() for term in priority)]
    sections.extend(item for item in toc if item not in sections)
    return sections[:3]


@register.simple_tag
def v4_considerations(article):
    """Return actual source headings and complete paragraphs, never generated advice."""
    soup = BeautifulSoup(str(article.get('html', '')), 'html.parser')
    result = []
    for heading in soup.select('h2[id]'):
        if not any(term in heading.get_text().casefold() for term in ('risk', 'suitab', 'limitation', 'recovery', 'aftercare', 'expect', 'safety')):
            continue
        paragraph = heading.find_next_sibling()
        text = paragraph.get_text(' ', strip=True) if paragraph and paragraph.name == 'p' else ''
        if text and len(text) <= 500:
            result.append({'anchor': heading['id'], 'title': heading.get_text(' ', strip=True), 'text': text})
        if len(result) == 2:
            break
    return result


@register.simple_tag
def v4_directory_lead(groups, index_kind, selected_concern):
    """Choose a live entry for the opening plate while keeping index order."""
    if index_kind == 'treatments' and not selected_concern:
        for group in groups:
            for entry in group['entries']:
                if entry['page'].slug == 'fractional-co2-laser':
                    return {'page': entry['page'], 'group': group['label']}
    return {'page': groups[0]['entries'][0]['page'], 'group': groups[0]['label']}


@register.simple_tag
def v4_related(page):
    current = getattr(page, 'slug', '')
    if isinstance(page, BlogPage):
        posts = BlogPage.objects.live().public().exclude(pk=page.pk).order_by('path')
        if current not in JOURNAL:
            return list(posts[:3])
        marks = ('post-acne-dark-marks', 'post-acne-red-marks')
        priorities = (*marks, 'oily-skin-and-acne') if current in marks else (
            'oily-skin-and-acne', 'acne-like-eruptions', 'blackheads', 'whiteheads',
        )
        candidates = {post.slug: post for post in posts.filter(slug__in=priorities)}
        related = [candidates[slug] for slug in priorities if slug in candidates][:2]
        acne_guide = TreatmentPage.objects.live().public().filter(slug='acne-treatment').first()
        if acne_guide:
            related.append(acne_guide)
        return related
    category = next((c for c in CONCERNS if current in c[4]), None)
    slugs = category[4] if category else ()
    return list(TreatmentPage.objects.live().public().filter(slug__in=slugs).exclude(pk=page.pk))[:3]


@register.simple_tag
def v4_scope(content):
    """Editorial navigation groups from existing approved navigation memberships."""
    groups = [
        {'key': 'medical', 'title': 'Medical dermatology', 'pages': content.get('medical', [])},
        {'key': 'procedural', 'title': 'Procedural & aesthetic care', 'pages': content.get('procedural', [])},
    ]
    for key in ('hair', 'laser'):
        spec = next(c for c in CONCERNS if c[0] == key)
        pages = list(TreatmentPage.objects.live().public().filter(slug__in=spec[4]).order_by('title'))
        groups.append({'key': key, 'title': spec[1], 'pages': pages})
    return [group for group in groups if group['pages']]
@register.simple_tag(takes_context=True)
def v13_terms_page(context):
    """Only the current site's published, release-eligible legal destination."""
    from wagtail.models import Site
    from home.models import StandardPage
    request=context.get('request')
    site=Site.find_for_request(request) if request else None
    if site is None:return None
    return StandardPage.objects.descendant_of(site.root_page).live().public().filter(
        slug='terms-and-conditions',noindex=False,hide_from_internal_search=False
    ).first()
