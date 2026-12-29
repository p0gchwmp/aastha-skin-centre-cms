#!/usr/bin/env python3
"""Phase 10.3H — Permanent Local All-Route SEO Regression Gate (zero external APIs).

Verifies all release routes (from /sitemap.xml + /search/) and all 19 held /areas/* routes
against a running local or clean-artifact server in either `staging` (noindex) or
`production` (indexable, canonical domain) mode.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
import urllib.error
import urllib.request
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from home.local_search import AREA_BY_SLUG


def fetch(base: str, path: str, host_header: str = ""):
    req = urllib.request.Request(base.rstrip("/") + path)
    if host_header:
        req.add_header("Host", host_header)
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return resp.status, dict(resp.headers), resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read().decode("utf-8", "replace")
    except Exception as e:
        return 0, {}, str(e)


def audit_server(base: str, mode: str, expected_origin: str = "", host_header: str = "") -> dict:
    errors: list[str] = []
    warnings: list[str] = []

    sm_status, _, sm_xml = fetch(base, "/sitemap.xml", host_header)
    if sm_status != 200 or "<urlset" not in sm_xml:
        errors.append(f"/sitemap.xml failed: status={sm_status}")
        locs = []
    else:
        locs = re.findall(r"<loc>(.*?)</loc>", sm_xml)

    if any("/areas/" in loc for loc in locs):
        errors.append("Held /areas/ URL leaked into /sitemap.xml!")

    # Robots check
    r_status, _, r_txt = fetch(base, "/robots.txt", host_header)
    if r_status != 200:
        errors.append(f"/robots.txt failed: status={r_status}")
    elif mode == "staging" and "Disallow: /" not in r_txt:
        errors.append("Staging robots.txt missing 'Disallow: /'")
    elif mode == "production" and "Allow: /" not in r_txt:
        errors.append("Production robots.txt missing 'Allow: /'")

    paths = sorted({re.sub(r"^https?://[^/]+", "", u) or "/" for u in locs})
    if "/search/" not in paths:
        paths.append("/search/")

    titles = Counter()
    descs = Counter()
    rows = []
    internal_hrefs: set[str] = set()

    for p in paths:
        st, hdrs, body = fetch(base, p, host_header)
        if st != 200:
            errors.append(f"Release route {p} returned HTTP {st}")
            rows.append({"path": p, "status": st})
            continue

        t_m = re.search(r"<title>(.*?)</title>", body, re.S | re.I)
        title = html.unescape(re.sub(r"\s+", " ", t_m.group(1)).strip()) if t_m else ""
        d_m = re.search(r'<meta\s+name="description"\s+content="(.*?)"', body, re.S | re.I)
        desc = html.unescape(re.sub(r"\s+", " ", d_m.group(1)).strip()) if d_m else ""
        c_m = re.search(r'<link\s+rel="canonical"\s+href="(.*?)"', body, re.S | re.I)
        canon = c_m.group(1).strip() if c_m else ""
        rob_m = re.search(r'<meta\s+name="robots"\s+content="(.*?)"', body, re.S | re.I)
        robots = rob_m.group(1).strip().lower() if rob_m else ""
        x_rob = (hdrs.get("X-Robots-Tag") or hdrs.get("x-robots-tag") or "").lower()

        if not title:
            errors.append(f"{p}: missing <title>")
        if re.search(r"aastha.*\|.*aastha", title, re.I):
            errors.append(f"{p}: double-brand title ({title})")
        if not desc:
            errors.append(f"{p}: missing meta description")
        if not canon:
            errors.append(f"{p}: missing canonical")
        elif mode == "production":
            if expected_origin and not canon.startswith(expected_origin):
                errors.append(f"{p}: canonical {canon} does not start with {expected_origin}")
            if "127.0.0.1" in canon or "localhost" in canon or "onrender.com" in canon:
                errors.append(f"{p}: staging/local host leaked in canonical ({canon})")

        if mode == "staging":
            if "noindex" not in robots:
                errors.append(f"{p}: staging meta robots missing noindex ({robots})")
            if "noindex" not in x_rob:
                errors.append(f"{p}: staging X-Robots-Tag missing noindex ({x_rob})")
        elif mode == "production" and p != "/search/":
            if "noindex" in robots:
                errors.append(f"{p}: unexpected noindex in production mode ({robots})")

        h1s = re.findall(r"<h1\b[^>]*>(.*?)</h1>", body, re.S | re.I)
        if len(h1s) != 1:
            errors.append(f"{p}: expected exactly 1 H1, found {len(h1s)}")

        imgs = re.findall(r"<img\b([^>]*)>", body, re.I)
        missing_alt = sum(1 for a in imgs if not re.search(r'\balt\s*=', a, re.I))
        if missing_alt:
            errors.append(f"{p}: {missing_alt} <img> tag(s) missing alt attribute")

        lds = re.findall(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', body, re.S | re.I)
        if not lds:
            errors.append(f"{p}: missing JSON-LD structured data")
        schema_types = []
        for raw in lds:
            try:
                obj = json.loads(html.unescape(raw))
                nodes = obj.get("@graph", [obj]) if isinstance(obj, dict) else []
                ids = [n.get("@id") for n in nodes if isinstance(n, dict) and n.get("@id")]
                if len(ids) != len(set(ids)):
                    errors.append(f"{p}: duplicate @id in JSON-LD graph")
                for n in nodes:
                    if isinstance(n, dict) and n.get("@type"):
                        schema_types.append(n["@type"])
                if "aggregateRating" in raw:
                    errors.append(f"{p}: forbidden aggregateRating found in JSON-LD")
            except Exception as exc:
                errors.append(f"{p}: invalid JSON-LD ({exc})")

        titles[title] += 1
        descs[desc] += 1
        if len(title) > 65:
            warnings.append(f"{p}: title > 65 chars ({len(title)}): {title}")

        for href in re.findall(r'href="(/[^"#?]*)"', body):
            if not href.startswith(("/assets/", "/media/", "/admin/", "/__")):
                internal_hrefs.add(href)

        rows.append({
            "path": p,
            "status": st,
            "title": title,
            "titleLen": len(title),
            "description": desc,
            "descLen": len(desc),
            "canonical": canon,
            "robots": robots,
            "h1Count": len(h1s),
            "schemaTypes": schema_types,
        })

    for t, c in titles.items():
        if t and c > 1:
            errors.append(f"Duplicate title ({c} pages): {t}")
    for d, c in descs.items():
        if d and c > 1:
            errors.append(f"Duplicate description ({c} pages): {d[:80]}")

    # Check internal link integrity against known release paths
    known_paths = set(paths)
    broken_internal = []
    for href in sorted(internal_hrefs):
        norm = href if href.endswith("/") else href + "/"
        if norm not in known_paths:
            st, _, _ = fetch(base, href, host_header)
            if st not in (200, 301, 302):
                broken_internal.append({"href": href, "status": st})
                errors.append(f"Broken internal link: {href} (HTTP {st})")

    # Verify all 19 held /areas/* routes return 404
    held_paths = ["/areas/"] + [f"/areas/{slug}/" for slug in sorted(AREA_BY_SLUG.keys())]
    held_non_404 = []
    for hp in held_paths:
        st, _, _ = fetch(base, hp, host_header)
        if st != 404:
            held_non_404.append({"path": hp, "status": st})
            errors.append(f"Held route {hp} returned HTTP {st} (expected 404)")

    return {
        "mode": mode,
        "base": base,
        "sitemapLocs": len(locs),
        "releaseRoutesAudited": len(rows),
        "heldRoutesAudited": len(held_paths),
        "heldRoutesAll404": len(held_non_404) == 0,
        "brokenInternalLinks": broken_internal,
        "errorCount": len(errors),
        "warningCount": len(warnings),
        "errors": errors,
        "warnings": warnings,
        "pages": rows,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", default="http://127.0.0.1:9190")
    parser.add_argument("--mode", choices=["staging", "production"], default="staging")
    parser.add_argument("--expected-origin", default="")
    parser.add_argument("--host-header", default="")
    parser.add_argument("--json", type=Path, default=None)
    args = parser.parse_args()

    report = audit_server(args.base, args.mode, args.expected_origin, args.host_header)
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    print(
        f"SEO ROUTE AUDIT [{args.mode}]: {report['releaseRoutesAudited']} release routes, "
        f"{report['sitemapLocs']} sitemap URLs, {report['heldRoutesAudited']} held routes (all404={report['heldRoutesAll404']}), "
        f"errors={report['errorCount']}, warnings={report['warningCount']}"
    )
    for err in report["errors"][:15]:
        print("  ERROR:", err)
    return 1 if report["errorCount"] > 0 else 0


if __name__ == "__main__":
    raise SystemExit(main())
