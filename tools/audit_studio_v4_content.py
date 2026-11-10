"""Compare public pages with Studio V4 rendered from a disposable local CMS."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import csv
import json
import os
from pathlib import Path
import re
import sys
from urllib.parse import urljoin, urlsplit

from bs4 import BeautifulSoup
import requests

LIVE = "https://www.aasthaskincentre.in"
PUBLIC_HOSTS = {"www.aasthaskincentre.in", "aasthaskincentre.in"}
EXCLUDED = {"admin", "api", "documents", "media", "static", "django-admin",
            "healthz", "sitemap.xml", "robots.txt"}
UTILITY_AND_REDIRECT_PROBES = {
    "/search/", "/conditions", "/treatments", "/blog", "/book-appointment", "/dr-cheena-langer",
}


def route(value, base=LIVE):
    parts = urlsplit(urljoin(base, value))
    path = parts.path or "/"
    if parts.hostname not in PUBLIC_HOSTS | {"localhost", "127.0.0.1"}:
        return None
    if path.split("/")[1] in EXCLUDED or "." in path.rsplit("/", 1)[-1]:
        return None
    return path


def normalize(value):
    return " ".join(re.findall(r"\w+", value.casefold()))


def inspect(html, url, status, robots=""):
    soup = BeautifulSoup(html, "html.parser")
    main = soup.find("main") or soup.body or soup
    canonical = soup.select_one('link[rel="canonical"]')
    desc = soup.select_one('meta[name="description"]')
    robots_meta = soup.select_one('meta[name="robots"]')
    schema = set()
    invalid_schema = 0

    def types(value):
        if isinstance(value, list):
            for item in value:
                types(item)
        if isinstance(value, dict):
            found = value.get("@type", [])
            schema.update([found] if isinstance(found, str) else found)
            for item in value.values():
                types(item)

    for node in soup.select('script[type="application/ld+json"]'):
        try:
            types(json.loads(node.get_text()))
        except (TypeError, ValueError):
            invalid_schema += 1

    def labels(selector):
        return [node.get_text(" ", strip=True) for node in main.select(selector)]

    def links(container):
        return sorted({path for a in container.select("a[href]") if (path := route(a["href"], url))})

    entries = []
    for item in main.select(".hub-category .hub-link, [data-v4-directory-entry] h3 a"):
        group = item.find_parent("section")
        heading = group.find("h2")
        label = item.find("strong") or item
        entries.append({
            "group": heading.get_text(" ", strip=True) if heading else "",
            "label": label.get_text(" ", strip=True),
            "destination": route(item["href"], url),
        })

    reading = main.select_one("article.prose, article.article-stack, .st-prose")
    paragraphs = [] if reading is None else [
        p.get_text(" ", strip=True) for p in reading.select("p")
        if not p.find_parent(class_={"article-cta", "clinic-choice-section", "care-sidebar",
                                     "consultation-sidebar"})
    ]
    index_signal = f"{robots} {robots_meta.get('content', '') if robots_meta else ''}".strip()
    return {
        "status": status, "title": soup.title.get_text(" ", strip=True) if soup.title else "",
        "h1": labels("h1"), "sections": labels("h2,h3"), "words": len(main.get_text(" ", strip=True).split()),
        "clinical_paragraphs": paragraphs,
        "clinical_text": normalize(main.get_text(" ", strip=True)),
        "canonical": canonical.get("href", "") if canonical else "",
        "description": desc.get("content", "") if desc else "",
        "robots": index_signal, "indexability": "noindex" if "noindex" in index_signal.lower() else (
            "indexable" if status == 200 else "non-200"
        ),
        "schema": sorted(schema), "invalid_schema": invalid_schema,
        "faq": [text for text in labels("h2,h3,summary") if re.search(r"\bfaq|frequently asked", text, re.I)],
        "disclaimer": [text for text in labels("h2,h3") if re.search(r"disclaimer|medical note", text, re.I)],
        "disclaimer_links": sorted({
            link for a in main.select("a[href]") if (link := route(a["href"], url)) == "/medical-disclaimer/"
        }),
        "cta": [a.get_text(" ", strip=True) for a in main.select(
            'a[href*="book-appointment"],a[href*="wa.me"],a[href^="tel:"]'
        )],
        "body_links": links(main), "discovery_links": links(soup),
        "images": sorted({urlsplit(img.get("src", "")).path for img in main.select("img[src]")}),
        "directory_entries": entries,
        "v4_scenes": sorted({node["data-v4-scene"] for node in main.select("[data-v4-scene]")}),
    }


def fetch(path):
    for attempt in range(2):
        try:
            response = requests.get(LIVE + path, timeout=18, headers={"User-Agent": "AasthaContentParity/1.0"})
            if urlsplit(response.url).hostname not in PUBLIC_HOSTS:
                return {"status": response.status_code, "final": response.url, "redirects": []}
            return {
                **inspect(response.text, response.url, response.status_code, response.headers.get("X-Robots-Tag", "")),
                "final": response.url, "redirects": [item.status_code for item in response.history],
            }
        except requests.RequestException as exc:
            if attempt == 1:
                return {"error": str(exc)}


def crawl(known):
    response = requests.get(LIVE + "/sitemap.xml", timeout=20)
    response.raise_for_status()
    sitemap = {route(node.get_text()) for node in BeautifulSoup(response.content, "xml").select("url > loc")}
    pages = {}
    pending = (sitemap | known | {"/"} | UTILITY_AND_REDIRECT_PROBES) - {None}
    with ThreadPoolExecutor(max_workers=5) as executor:
        while pending:
            paths = sorted(pending)
            for path, record in zip(paths, executor.map(fetch, paths)):
                pages[path] = record
            pending = {
                link for path in paths for link in pages[path].get("discovery_links", [])
            } - pages.keys()
    return {"sitemap": sorted(sitemap - {None}), "pages": pages}


def local_pages():
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    os.environ["DJANGO_SETTINGS_MODULE"] = "aastha_cms.settings.quality"
    os.environ.pop("DATABASE_URL", None)
    os.environ["AASTHA_STUDIO_V4"] = "1"
    os.environ["AASTHA_EDITORIAL_V37"] = "1"
    os.environ["PUBLIC_SITE_URL"] = LIVE
    import django
    django.setup()
    from django.conf import settings
    from django.test import Client, override_settings
    from wagtail.contrib.redirects.models import Redirect
    from wagtail.models import Page, Site
    from home.models import ExactPageLayout

    if settings.DATABASES["default"]["ENGINE"] != "django.db.backends.sqlite3":
        raise RuntimeError("Audit requires disposable SQLite.")
    with override_settings(ALLOWED_HOSTS=[*settings.ALLOWED_HOSTS, "www.aasthaskincentre.in"]):
        site = Site.objects.get(is_default_site=True)
        published = Page.objects.descendant_of(site.root_page, inclusive=True).live().public().specific()
        records = {}
        layout_paths = set(ExactPageLayout.objects.filter(enabled=True).values_list("path", flat=True))
        for page in published:
            path = urlsplit(page.get_url() or "").path
            if path:
                records[path] = {
                    "model": type(page).__name__, "id": page.pk, "title": page.title,
                    "layout_mode": getattr(page, "layout_mode", ""),
                    "exact_layout": path in layout_paths,
                    "medical_review_date": str(getattr(page, "medical_review_date", None) or ""),
                }
        redirects = {r.old_path: r.link for r in Redirect.objects.filter(is_permanent=True)}
        client = Client(HTTP_HOST="www.aasthaskincentre.in")
        response = client.get("/sitemap.xml", secure=True)
        sitemap = {route(n.get_text()) for n in BeautifulSoup(response.content, "xml").select("url > loc")}
    return client, records, redirects, sitemap


def compare(path, source, target, identity, redirect):
    clinical = identity.get("model") in {"BlogPage", "TreatmentPage", "ConditionPage"}
    clinical_text = target.get("clinical_text", "")
    sample = [] if source.get("redirects") else [
        p for p in source.get("clinical_paragraphs", []) if len(normalize(p).split()) >= 8
    ]
    def clinical_normalize(p):
        return normalize(p.replace("MBBS, MD Dermatology", "MD Dermatology, Venereology & Leprology"))

    unmatched = [p for p in sample if clinical_normalize(p) not in clinical_text]
    matched = len(sample) - len(unmatched)
    source_headings = source.get("sections", [])
    local_headings = {normalize(h) for h in target.get("sections", [])}
    missing = [h for h in source_headings if normalize(h) not in local_headings]
    status = "REVIEW_REQUIRED"
    if source.get("redirects") or target.get("status") in (301, 302, 307, 308):
        src_final = route(source.get("final", "")) if source.get("redirects") else None
        dst_final = route(redirect) if redirect else None
        status = "REDIRECTED" if src_final == dst_final and src_final else "REVIEW_REQUIRED"
    elif source.get("status") == 200 and target["status"] == 404:
        status = "MISSING"
    elif source.get("status") == 200 and target["status"] == 200:
        if clinical and sample and matched < len(sample):
            status = "PARTIAL"
        elif source.get("faq") and not target.get("faq"):
            status = "PARTIAL"
    return {
        "path": path, "status": status, "source": source, "v4": target, "cms": identity,
        "v4_destination": redirect or path,
        "source_only_headings": missing,
        "clinical_paragraphs_checked": len(sample), "clinical_paragraphs_matched": matched,
        "clinical_differences": [
            "Unverified faculty wording" if "invited faculty" in p.casefold()
            else "Qualification or clinic introduction" if p.startswith(("Consult Dr. ", "Dr. Cheena Langer"))
            else "Paragraph requires source review"
            for p in unmatched
        ],
        "source_only_body_links": sorted(set(source.get("body_links", [])) - set(target.get("body_links", []))),
        "visual_review": "Rendered scene IDs recorded. Composition and interaction require browser review.",
        "media_rights": "URLs only. Rights and clinical consent require the placement register.",
    }


def export(out, source, client, identities, redirects, local_sitemap):
    rows = []
    for path in sorted(source["pages"].keys() | identities.keys() | redirects.keys()):
        live = source["pages"].get(path, {}).copy()
        live.setdefault("disclaimer_links", [
            link for link in live.get("body_links", []) if link == "/medical-disclaimer/"
        ])
        response = client.get(path, secure=True)
        local = inspect(response.content.decode("utf-8", errors="replace"), LIVE + path,
                        response.status_code, response.get("X-Robots-Tag", ""))
        row = compare(path, live, local, identities.get(path, {}), response.get("Location") or redirects.get(path))
        row["source_sitemap"] = path in source["sitemap"]
        row["v4_sitemap"] = path in local_sitemap
        for page in (live, local):
            for key in ("clinical_paragraphs", "clinical_text", "discovery_links"):
                page.pop(key, None)
        rows.append(row)
    (out / "source-to-v4.json").write_text(json.dumps(rows, indent=2, ensure_ascii=False), encoding="utf-8")
    with (out / "directory-mapping.csv").open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["source_directory", "category", "entry", "canonical_guide", "status"])
        for row in rows:
            if row["path"] not in ("/conditions/", "/treatments/"):
                continue
            clinical_entries = row["source"].get("directory_entries", [])
            v4_entries = row["v4"].get("directory_entries", [])
            counts = Counter(entry["destination"] for entry in clinical_entries)
            for entry in clinical_entries:
                status = "MISSING" if entry not in v4_entries else (
                    "MERGED" if counts[entry["destination"]] > 1 else "COMPLETE"
                )
                writer.writerow([row["path"], entry["group"], entry["label"], entry["destination"], status])
    columns = ["path", "status", "v4_destination", "source_sitemap", "v4_sitemap",
               "clinical_paragraphs_matched", "clinical_paragraphs_checked", "clinical_differences", "source_only_headings",
               "source_only_body_links", "visual_review", "media_rights"]
    subfields = ("status", "canonical", "title", "h1", "sections", "words", "faq",
                 "disclaimer", "disclaimer_links", "cta", "body_links", "images", "description", "schema",
                 "indexability", "robots", "v4_scenes")
    header = [*columns, "cms_model", "cms_id", "cms_layout", "cms_exact_layout", "cms_review_date",
              *(f"{side}_{field}" for side in ("source", "v4") for field in subfields)]
    with (out / "source-to-v4.csv").open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(header)
        for row in rows:
            values = [row[k] for k in columns]
            values.extend(row["cms"].get(k, "") for k in ("model", "id", "layout_mode", "exact_layout", "medical_review_date"))
            values.extend(row[side].get(k, "") for side in ("source", "v4") for k in subfields)
            writer.writerow([" | ".join(v) if isinstance(v, list) else v for v in values])
    print(f"{len(rows)} routes, {len(source['sitemap'])} live sitemap, {len(local_sitemap)} local sitemap")
    print(dict(Counter(row["status"] for row in rows)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--reuse-crawl", action="store_true")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    client, identities, redirects, local_sitemap = local_pages()
    cache = args.out / "crawl-cache.json"
    if args.reuse_crawl:
        source = json.loads(cache.read_text(encoding="utf-8"))
    else:
        source = crawl(identities.keys() | redirects.keys())
        cache.write_text(json.dumps(source, ensure_ascii=False), encoding="utf-8")
    export(args.out, source, client, identities, redirects, local_sitemap)


if __name__ == "__main__":
    main()
