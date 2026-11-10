"""Small editorial extracts from existing published Wagtail snapshots."""

from bs4 import BeautifulSoup

from .models import ExactPageLayout
from .templatetags.exact_pages import normalise_path


def supporting_content(page, request, family):
    layout = ExactPageLayout.objects.filter(
        path=normalise_path(page.url or request.path), enabled=True
    ).first()
    if not layout:
        return {}

    source = BeautifulSoup(layout.html, "html.parser")
    if family == "booking":
        return {"faq": booking_faq(source)}

    sections = {"faq": profile_faq(source, family)}
    if family == "doctor":
        sections["links"] = care_links(source, ".focus-link-grid")
        sections["steps"] = care_steps(source.select(".value-grid .value-card"))
        heading = next((
            node for node in source.select(".article-section h2")
            if node.get_text(" ", strip=True) == "Diagnosis before treatment"
        ), None)
        if heading:
            paragraph = heading.find_next_sibling("p")
            sections["approach"] = paragraph.get_text(" ", strip=True) if paragraph else ""
    elif family == "location":
        sections["links"] = care_links(source, ".service-link-grid")
    elif family == "about":
        sections["steps"] = care_steps(source.select(".process-grid .process-step"))
        sections["groups"] = []
        for category in source.select(".hub-category"):
            title = category.find("h2")
            if title:
                sections["groups"].append({
                    "title": title.get_text(" ", strip=True),
                    "links": care_links(category, ".hub-link-grid"),
                })
    return sections


def booking_faq(source):
    results = []
    for entry in source.select(".appointment-faq-section details"):
        question = entry.find("summary")
        answer = entry.select_one(".faq-answer")
        if question and answer:
            label = question.get_text(" ", strip=True)
            # The V4 form prepares the message. The visitor sends it separately.
            if label != "Is the appointment confirmed immediately?":
                results.append((label, answer.get_text(" ", strip=True)))
    return results


def profile_faq(source, family):
    """Recover the original questions without surfacing stale timing or fee copy."""
    if family not in {"doctor", "location"}:
        return []
    results = []
    answer_types = (
        ("what are dr.", "credential"),
        ("which dermatologist", "credential"),
        ("what are the doctor consultation timings", "doctor_hours"),
        ("is the karan nagar clinic open on sunday", "sunday"),
        ("is the paloura chowk clinic open on sunday", "sunday"),
        ("how much is", "fee"),
        ("where does dr.", "branches"),
        ("which concerns", "published"),
        ("how much experience", "published"),
        ("are walk-in patients", "published"),
    )
    for entry in source.select(".faq-section details"):
        question = entry.find("summary")
        answer = entry.select_one(".faq-answer")
        if not question or not answer:
            continue
        label = question.get_text(" ", strip=True)
        mode = next((mode for prefix, mode in answer_types if label.casefold().startswith(prefix)), "")
        if mode:
            published_answer = answer.get_text(" ", strip=True).removeprefix("The approved clinic statement is that ")
            results.append({
                "question": label,
                "mode": mode,
                "answer": published_answer if mode == "published" else "",
            })
    return results


def care_links(source, selector):
    links = []
    for link in source.select(f"{selector} a[href^='/']"):
        path = link["href"]
        if not path.startswith(("/conditions/", "/treatments/")):
            continue
        label = link.find("strong") or link
        note = link.find("span")
        links.append({
            "url": path,
            "label": label.get_text(" ", strip=True),
            "note": note.get_text(" ", strip=True) if note else "",
        })
    return links


def care_steps(nodes):
    result = []
    for node in nodes:
        title, text = node.find("h3"), node.find("p")
        if title and text:
            result.append({"title": title.get_text(" ", strip=True), "text": text.get_text(" ", strip=True)})
    return result
