"""Compare the local review to the accepted release route manifest."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
from xml.etree import ElementTree

from bs4 import BeautifulSoup


def get(port, route, host=None):
    request = Request(f"http://127.0.0.1:{port}{route}", headers={"Host": host} if host else {})
    try:
        with urlopen(request, timeout=25) as response:
            return response.status, response.read().decode(errors="replace").replace(f"127.0.0.1:{port}", "loopback")
    except HTTPError as error:
        return error.code, ""


def metadata(body):
    page = BeautifulSoup(body, "html.parser")
    canonical = page.select_one('link[rel="canonical"]')
    description = page.select_one('meta[name="description"]')
    robots = page.select_one('meta[name="robots"]')
    graphs = [json.loads(tag.get_text()) for tag in page.select('script[type="application/ld+json"]')]
    return {
        "title": page.title.get_text(),
        "canonical": canonical["href"] if canonical else "",
        "description": description["content"] if description else "",
        "robots": robots["content"] if robots else "",
        "schemaSha256": hashlib.sha256(json.dumps(graphs, sort_keys=True).encode()).hexdigest(),
    }


def check_release(route):
    before, baseline = get(9040, route)
    after, candidate = get(9041, route)
    safe, _ = get(9042, route)
    assert before == after == safe == 200, (route, before, after, safe)
    expected, actual = metadata(baseline), metadata(candidate)
    assert expected == actual and urlsplit(actual["canonical"]).path == route, (route, expected, actual)
    return route, actual


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path, help="Accepted hosted-preflight candidate.json")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    inventory = json.loads(args.manifest.read_text(encoding="utf-8-sig"))["renderers"]["v4"]
    with ThreadPoolExecutor(max_workers=4) as executor:
        release = dict(executor.map(check_release, inventory["releaseRoutes"]))
    held = {route: get(9042, route + "?prototype=studio&artwork-study=1")[0] for route in inventory["heldRoutes"]}
    assert len(release) == 77 and len(held) == 19 and set(held.values()) == {404}, held
    status, xml = get(9042, "/sitemap.xml")
    sitemap = sorted(urlsplit(node.text).path for node in ElementTree.fromstring(xml).findall(".//{*}loc"))
    assert status == 200 and sitemap == sorted(urlsplit(url).path for url in inventory["sitemap"]), sitemap
    private = {
        path: get(9042, path + "?prototype=studio&artwork-study=1")[0] for path in (
            "/__visual-pilot/exhibition-960.webp",
            "/__cystic-artwork/original.png",
            "/__eruptions-artwork/original.png",
            "/__psoriasis-artwork/original.png",
            "/__co2-artwork/original.png",
            "/__page-artwork/eczema/original.png",
            "/assets/images/studio-v4-avatar/dew.webp",
            "/assets/images/clinical-results/acne-treatment/acne-treatment-01.webp",
        )
    }
    assert set(private.values()) == {404}, private
    for route in ("/", "/treatments/", "/blog/acne-like-eruptions/", "/book-appointment/"):
        status, html = get(9043, route)
        assert status == 200 and "data-v4-release" not in html and "studio-v4-premium" not in html, route
    unauthorized_host, _ = get(9041, "/", "unauthorized.invalid")
    assert unauthorized_host == 400, unauthorized_host
    status, booking = get(9041, "/book-appointment/")
    text = BeautifulSoup(booking, "html.parser").get_text(" ", strip=True)
    assert status == 200 and "₹500" in text and "10 days" in text and "same concern" in text
    args.output.write_text(json.dumps({
        "releaseMetadataParity": release,
        "heldWithoutPrivateMedia": held,
        "sitemap": sitemap,
        "rejectedPrivateAssets": private,
        "rejectedUnexpectedHost": unauthorized_host,
        "legacyRenderer": ["/", "/treatments/", "/blog/acne-like-eruptions/", "/book-appointment/"],
        "bookingPolicy": {"consultationRs": 500, "includedSameConcernFollowUpDays": 10},
    }, indent=2), encoding="utf-8")
    print(f"{len(release)} routes with metadata and schema parity, {len(held)} held 404s, {len(sitemap)} sitemap URLs")


if __name__ == "__main__":
    main()
