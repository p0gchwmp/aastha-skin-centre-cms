"""Phase 10.1B — Live Online Geographical Routing & Clinic Recommendation Service.

Architecture:
- Live Geocoding + Road Distance/Duration Routing to BOTH Aastha Jammu clinics:
    1. Commercial Free-Tier Providers (zero recurring cost when owner adds free API key):
       - Geoapify (`GEOAPIFY_API_KEY`, 3,000 credits/day free commercial, no credit card, ODbL attribution)
       - OpenRouteService (`ORS_API_KEY`, ~2,000–8,000 req/day free commercial, CC-BY-SA 4.0 attribution)
    2. Zero-Config OpenStreetMap Live Adapter (active immediately for local/evaluation QA):
       - Nominatim (`nominatim.openstreetmap.org`, strict <=1 req/s rate limiter + 24h cache)
       - OSRM (`router.project-osrm.org`, road distance & duration for driving/foot/cycling + 24h cache)
       - Note: Public OSRM demo server is for evaluation/prototyping; commercial production should
         enable GEOAPIFY_API_KEY, ORS_API_KEY, or a self-hosted OSRM instance (single env var switch).
    3. Offline CMS Locality Fallback:
       - If live geocoding/routing fails or times out, NEVER invent km or travel minutes!
       - Discloses temporary routing unavailability, checks CMS JammuLocalityRecommendation if
         available, and returns verified Google Maps links & published timings for both clinics.

Privacy & Security:
- Strictly gated behind `derma_dew_enabled(request)` (404 on production-safe 9186).
- Same-origin check (403), 2 KB payload cap (413), per-IP rate limit (429).
- Optional GPS coordinates (`lat`, `lon`) are accepted ONLY after explicit browser user action,
  never persisted in DB/logs/analytics, and never forwarded to external AI providers.
"""

from __future__ import annotations

import json
import math
import os
import re
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

from django.http import Http404, JsonResponse
from django.views.decorators.csrf import csrf_exempt

from home.studio_v4_derma_dew import build_derma_dew_payload, derma_dew_enabled
from home.studio_v4_jammu_knowledge import get_live_localities

MAX_ROUTE_BODY_BYTES = 2048
CACHE_TTL_SECONDS = 86400  # 24h TTL for geocoding & road routes
USER_AGENT = "AasthaSkinCentreCMS/1.0 (https://www.aasthaskincentre.in; clinic-routing)"

# Verified default coordinates for both Aastha Jammu clinics (overridden automatically if
# Wagtail ClinicLocalSEOProfile latitude/longitude are set by clinic editors).
DEFAULT_CLINIC_COORDS = {
    "karan-nagar": {"lat": 32.7438, "lon": 74.8661},
    "paloura": {"lat": 32.7582, "lon": 74.8371},
}

# Jammu & Kashmir / Jammu District bias bounding boxes (lon_min, lat_max, lon_max, lat_min)
JAMMU_CITY_VIEWBOX = "74.60,32.95,75.12,32.55"
JAMMU_VIEWBOX = "73.8,34.7,76.8,32.1"

_LOCK = threading.Lock()
_GEO_CACHE: dict[str, tuple[float, dict[str, Any] | None]] = {}
_ROUTE_CACHE: dict[str, tuple[float, dict[str, Any] | None]] = {}
_RATE_BUCKETS: dict[str, list[float]] = {}
_LAST_NOMINATIM_TS = 0.0


def _check_ip_rate(request, limit: int = 35, window_s: int = 60) -> bool:
    ip = (request.META.get("HTTP_X_FORWARDED_FOR") or request.META.get("REMOTE_ADDR") or "local").split(",")[0].strip()
    now = time.time()
    with _LOCK:
        hits = [t for t in _RATE_BUCKETS.get(ip, []) if now - t < window_s]
        if len(hits) >= limit:
            _RATE_BUCKETS[ip] = hits
            return False
        hits.append(now)
        _RATE_BUCKETS[ip] = hits
    return True


def _http_get_json(url: str, headers: dict[str, str] | None = None, timeout_s: float = 6.5) -> Any:
    req = urllib.request.Request(url, headers=headers or {"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout_s) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _http_post_json(url: str, payload: dict[str, Any], headers: dict[str, str], timeout_s: float = 6.5) -> Any:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=timeout_s) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _resolve_clinic_coords(clinics: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Attaches verified coordinates from Wagtail SEO profiles (if populated) or verified clinic defaults."""
    profile_coords: dict[str, tuple[float, float]] = {}
    try:
        from seo_support.models import ClinicLocalSEOProfile

        for prof in ClinicLocalSEOProfile.objects.select_related("clinic").all():
            if prof.latitude is not None and prof.longitude is not None and prof.clinic_id:
                profile_coords[prof.clinic.slug] = (float(prof.latitude), float(prof.longitude))
    except Exception:
        pass

    if not clinics:
        clinics = [
            {
                "slug": "karan-nagar",
                "name": "Karan Nagar",
                "url": "/locations/karan-nagar/",
                "address": "Lane 2, Karan Nagar, near Amphalla Chowk, Jammu, Jammu & Kashmir – 180005",
                "mapsUrl": "https://maps.app.goo.gl/pHCQ1r4crKuZBSi98",
                "clinicHours": "10:00 AM–8:00 PM",
                "doctorHours": "11:00 AM–3:00 PM (confirm same-day availability)",
            },
            {
                "slug": "paloura",
                "name": "Paloura Chowk",
                "url": "/locations/paloura/",
                "address": "Paloura Chowk, Top Paloura, opposite Government Senior Secondary School, Jammu, Jammu & Kashmir – 181121",
                "mapsUrl": "https://maps.app.goo.gl/kh4AqZoUkscpEgWc8",
                "clinicHours": "10:00 AM–8:00 PM",
                "doctorHours": "6:00 PM–8:00 PM (confirm same-day availability)",
            },
        ]

    enriched = []
    for c in clinics:
        slug = c.get("slug", "")
        if slug in profile_coords:
            lat, lon = profile_coords[slug]
        else:
            d = DEFAULT_CLINIC_COORDS.get(slug) or DEFAULT_CLINIC_COORDS["karan-nagar"]
            lat, lon = d["lat"], d["lon"]
        enriched.append({**c, "lat": lat, "lon": lon})
    return enriched


def _haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return r * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


# Common Jammu/J&K spelling variations normalised before geocoding
_PLACE_SPELLING_NORMALISER = (
    (re.compile(r"\b(rupnagar|rupnagr|roopnagar|roopngar|rup\s+nagar|रूपनगर)\b", re.I), "Roop Nagar"),
    (re.compile(r"\b(palora|ploura|palura|पलौरा|پلورا)\b", re.I), "Paloura"),
    (re.compile(r"\b(amphala|amfalla|अम्फल्ला|امپھلہ)\b", re.I), "Amphalla"),
    (re.compile(r"\b(janipr|janipura|जानीपुर|جانی\s*پور)\b", re.I), "Janipur"),
    (re.compile(r"\b(bantlab|ban\s+talab|बंतालाब|بنتالاب)\b", re.I), "Bantalab"),
    (re.compile(r"\b(gandhinagr|गांधी\s*नगर|گاندھی\s*نگر)\b", re.I), "Gandhi Nagar"),
    (re.compile(r"\b(trikutanagar|त्रिकुटा\s*नगर)\b", re.I), "Trikuta Nagar"),
    (re.compile(r"\b(chani\s+himmat|channi|छन्नी\s*हिम्मत)\b", re.I), "Channi Himmat"),
    (re.compile(r"\b(narwal\s*mandi|नरवाल)\b", re.I), "Narwal"),
    (re.compile(r"\b(bari\s+brahmina|baribrahmana)\b", re.I), "Bari Brahmana"),
    (re.compile(r"\b(akhnur|अखनूर)\b", re.I), "Akhnoor"),
    (re.compile(r"\b(udhampor|उधमपुर)\b", re.I), "Udhampur"),
    (re.compile(r"\b(rajori|राजौरी)\b", re.I), "Rajouri"),
    (re.compile(r"\b(punch|पुंछ)\b", re.I), "Poonch"),
    (re.compile(r"\b(srinagr|श्रीनगर|سرینگر)\b", re.I), "Srinagar"),
    (re.compile(r"\b(raghunath\s*bazar)\b", re.I), "Raghunath Bazaar"),
    (re.compile(r"\b(rehari\s*colony)\b", re.I), "Rehari"),
)


def _normalise_place_query(raw: str) -> str:
    s = re.sub(r"\s+", " ", str(raw or "").strip())
    for pat, repl in _PLACE_SPELLING_NORMALISER:
        s = pat.sub(repl, s)
    return s.strip(" ,.?!")


def geocode_place_live(raw_place: str) -> dict[str, Any] | None:
    """Geocodes any locality, village, landmark or town with Jammu & Kashmir geographic bias."""
    place = _normalise_place_query(raw_place)
    if not place or len(place) < 2:
        return None
    cache_key = place.lower()
    now = time.time()
    with _LOCK:
        cached = _GEO_CACHE.get(cache_key)
        if cached and now - cached[0] < CACHE_TTL_SECONDS:
            return cached[1]

    result = None

    # 1. Commercial Free-Tier Geoapify (if owner configures GEOAPIFY_API_KEY)
    geoapify_key = os.environ.get("GEOAPIFY_API_KEY", "").strip()
    if geoapify_key and not result:
        try:
            params = urllib.parse.urlencode({
                "text": f"{place}, Jammu and Kashmir, India",
                "bias": "proximity:74.8570,32.7266",
                "filter": "countrycode:in",
                "limit": 3,
                "apiKey": geoapify_key,
            })
            data = _http_get_json(f"https://api.geoapify.com/v1/geocode/search?{params}")
            feats = data.get("features") or []
            if feats:
                best = feats[0]
                lon, lat = best["geometry"]["coordinates"]
                props = best.get("properties") or {}
                result = {
                    "lat": float(lat),
                    "lon": float(lon),
                    "displayName": props.get("formatted") or place,
                    "provider": "geoapify",
                    "attribution": "Powered by Geoapify | © OpenStreetMap contributors",
                }
        except Exception:
            pass

    # 2. Commercial Free-Tier OpenRouteService Pelias (if owner configures ORS_API_KEY)
    ors_key = os.environ.get("ORS_API_KEY", "").strip()
    if ors_key and not result:
        try:
            params = urllib.parse.urlencode({
                "api_key": ors_key,
                "text": f"{place}, Jammu and Kashmir, India",
                "focus.point.lat": "32.7266",
                "focus.point.lon": "74.8570",
                "boundary.country": "IN",
                "size": 3,
            })
            data = _http_get_json(f"https://api.openrouteservice.org/geocode/search?{params}")
            feats = data.get("features") or []
            if feats:
                best = feats[0]
                lon, lat = best["geometry"]["coordinates"]
                props = best.get("properties") or {}
                result = {
                    "lat": float(lat),
                    "lon": float(lon),
                    "displayName": props.get("label") or place,
                    "provider": "openrouteservice",
                    "attribution": "© openrouteservice.org by HeiGIT | © OpenStreetMap contributors",
                }
        except Exception:
            pass

    # 3. Zero-Config OpenStreetMap Nominatim (strictly rate-limited <= 1 req/s, J&K-bounded first!)
    if not result:
        has_outside_city = bool(re.search(
            r"\b(srinagar|kashmir|delhi|chandigarh|pathankot|amritsar|ludhiana|jalandhar|kathua|samba|udhampur|rajouri|poonch|reasi|doda|kishtwar|katra|anantnag|baramulla|batote|ramban|hiranagar|billawar|basohli|ramnagar|nowshera|vijaypur|bishnah|akhnoor|rs\s*pura|r\.?s\.?\s*pura)\b",
            place,
            re.I,
        ))
        # Ordered candidate queries: (query_string, viewbox, bounded)
        # Try bounded Jammu district first for local neighbourhoods so Barnai, Mishriwala,
        # Raghunath Bazaar, Rehari, Karan Nagar never match out-of-state homonyms!
        nominatim_attempts: list[tuple[str, str, int]] = []
        if not has_outside_city:
            nominatim_attempts.append((f"{place}, Jammu", JAMMU_CITY_VIEWBOX, 1))
            nominatim_attempts.append((place, JAMMU_CITY_VIEWBOX, 1))
            nominatim_attempts.append((f"{place}, Jammu and Kashmir, India", JAMMU_VIEWBOX, 1))
        else:
            nominatim_attempts.append((f"{place}, Jammu and Kashmir, India", JAMMU_VIEWBOX, 1))
            nominatim_attempts.append((f"{place}, India", JAMMU_VIEWBOX, 0))

        for q_try, vbox, bounded in nominatim_attempts:
            try:
                global _LAST_NOMINATIM_TS
                with _LOCK:
                    wait_s = max(0.0, 1.05 - (time.time() - _LAST_NOMINATIM_TS))
                    if wait_s > 0:
                        time.sleep(wait_s)
                    _LAST_NOMINATIM_TS = time.time()
                p_dict = {
                    "format": "json",
                    "limit": 5,
                    "countrycodes": "in",
                    "viewbox": vbox,
                    "q": q_try,
                }
                if bounded:
                    p_dict["bounded"] = "1"
                params = urllib.parse.urlencode(p_dict)
                rows = _http_get_json(f"https://nominatim.openstreetmap.org/search?{params}")
                if isinstance(rows, list) and rows:
                    rows.sort(key=lambda r: _haversine_km(float(r["lat"]), float(r["lon"]), 32.735, 74.855))
                    best = rows[0]
                    result = {
                        "lat": float(best["lat"]),
                        "lon": float(best["lon"]),
                        "displayName": best.get("display_name") or place,
                        "provider": "osm-nominatim",
                        "attribution": "© OpenStreetMap contributors (ODbL)",
                    }
                    break
            except Exception:
                continue

    # 4. Secondary OSM Photon fallback (bounded to Jammu/J&K first so local villages/colonies stay in Jammu!)
    if not result:
        photon_tries = [
            {"q": f"{place} Jammu", "lat": "32.735", "lon": "74.855", "bbox": "74.55,32.52,75.15,32.98", "limit": 5},
            {"q": place, "lat": "32.735", "lon": "74.855", "bbox": "73.70,32.10,77.00,34.80", "limit": 5},
            {"q": f"{place} India", "lat": "32.735", "lon": "74.855", "limit": 5},
        ]
        for p_try in photon_tries:
            try:
                params = urllib.parse.urlencode(p_try)
                data = _http_get_json(f"https://photon.komoot.io/api/?{params}")
                feats = data.get("features") or []
                india_feats = [
                    f for f in feats
                    if 6.0 <= float(f["geometry"]["coordinates"][1]) <= 37.5
                    and 68.0 <= float(f["geometry"]["coordinates"][0]) <= 97.5
                ]
                if india_feats:
                    india_feats.sort(
                        key=lambda f: _haversine_km(
                            float(f["geometry"]["coordinates"][1]),
                            float(f["geometry"]["coordinates"][0]),
                            32.735,
                            74.855,
                        )
                    )
                    best = india_feats[0]
                    lon, lat = best["geometry"]["coordinates"]
                    props = best.get("properties") or {}
                    parts = [props.get("name"), props.get("city") or props.get("district"), props.get("state")]
                    result = {
                        "lat": float(lat),
                        "lon": float(lon),
                        "displayName": ", ".join(p for p in parts if p) or place,
                        "provider": "osm-photon",
                        "attribution": "© OpenStreetMap contributors (Photon)",
                    }
                    break
            except Exception:
                continue

    with _LOCK:
        _GEO_CACHE[cache_key] = (now, result)
    return result


def compute_road_route_live(
    orig_lat: float,
    orig_lon: float,
    dest_lat: float,
    dest_lon: float,
    mode: str = "driving",
) -> dict[str, Any] | None:
    """Computes genuine road distance (km) and estimated journey duration (minutes)."""
    clean_mode = mode if mode in {"driving", "walking", "cycling"} else "driving"
    cache_key = f"{clean_mode}:{orig_lat:.4f},{orig_lon:.4f}->{dest_lat:.4f},{dest_lon:.4f}"
    now = time.time()
    with _LOCK:
        cached = _ROUTE_CACHE.get(cache_key)
        if cached and now - cached[0] < CACHE_TTL_SECONDS:
            return cached[1]

    route = None

    # 1. Geoapify Routing API (commercial free tier when GEOAPIFY_API_KEY configured)
    geoapify_key = os.environ.get("GEOAPIFY_API_KEY", "").strip()
    if geoapify_key and not route:
        g_mode = {"driving": "drive", "walking": "walk", "cycling": "bicycle"}[clean_mode]
        try:
            params = urllib.parse.urlencode({
                "waypoints": f"{orig_lat},{orig_lon}|{dest_lat},{dest_lon}",
                "mode": g_mode,
                "apiKey": geoapify_key,
            })
            data = _http_get_json(f"https://api.geoapify.com/v1/routing?{params}")
            feats = data.get("features") or []
            if feats:
                props = feats[0].get("properties") or {}
                dist_m = float(props.get("distance") or 0)
                dur_s = float(props.get("time") or 0)
                if dist_m > 0:
                    route = {
                        "distanceKm": round(dist_m / 1000.0, 1),
                        "durationMin": max(1, int(round(dur_s / 60.0))),
                        "mode": clean_mode,
                        "provider": "geoapify",
                        "attribution": "Powered by Geoapify | © OpenStreetMap contributors",
                    }
        except Exception:
            pass

    # 2. OpenRouteService Directions API (commercial free tier when ORS_API_KEY configured)
    ors_key = os.environ.get("ORS_API_KEY", "").strip()
    if ors_key and not route:
        ors_profile = {"driving": "driving-car", "walking": "foot-walking", "cycling": "cycling-regular"}[clean_mode]
        try:
            data = _http_post_json(
                f"https://api.openrouteservice.org/v2/directions/{ors_profile}",
                {"coordinates": [[orig_lon, orig_lat], [dest_lon, dest_lat]]},
                headers={"Authorization": ors_key, "Content-Type": "application/json", "User-Agent": USER_AGENT},
            )
            routes = data.get("routes") or []
            if routes:
                summary = routes[0].get("summary") or {}
                dist_m = float(summary.get("distance") or 0)
                dur_s = float(summary.get("duration") or 0)
                if dist_m > 0:
                    route = {
                        "distanceKm": round(dist_m / 1000.0, 1),
                        "durationMin": max(1, int(round(dur_s / 60.0))),
                        "mode": clean_mode,
                        "provider": "openrouteservice",
                        "attribution": "© openrouteservice.org by HeiGIT | © OpenStreetMap contributors",
                    }
        except Exception:
            pass

    # 3. OpenStreetMap OSRM Live Road Routing (configurable OSRM_BASE_URL for self-hosted commercial use,
    #    defaulting to router.project-osrm.org for local evaluation/QA)
    if not route:
        osrm_base = os.environ.get("OSRM_BASE_URL", "https://router.project-osrm.org").rstrip("/")
        osrm_profile = {"driving": "driving", "walking": "foot", "cycling": "bike"}[clean_mode]
        try:
            url = f"{osrm_base}/route/v1/{osrm_profile}/{orig_lon:.6f},{orig_lat:.6f};{dest_lon:.6f},{dest_lat:.6f}?overview=false"
            data = _http_get_json(url)
            if data.get("code") == "Ok" and data.get("routes"):
                r0 = data["routes"][0]
                dist_m = float(r0.get("distance") or 0)
                dur_s = float(r0.get("duration") or 0)
                if dist_m > 0:
                    route = {
                        "distanceKm": round(dist_m / 1000.0, 1),
                        "durationMin": max(1, int(round(dur_s / 60.0))),
                        "mode": clean_mode,
                        "provider": "osrm-selfhosted" if "project-osrm.org" not in osrm_base else "osrm-osm",
                        "attribution": "Road routing via OSRM / © OpenStreetMap contributors (estimated without live traffic)",
                    }
        except Exception:
            pass

    with _LOCK:
        _ROUTE_CACHE[cache_key] = (now, route)
    return route


def _build_google_maps_directions_url(clinic: dict[str, Any], orig_lat: float | None = None, orig_lon: float | None = None, mode: str = "driving") -> str:
    base_url = clinic.get("mapsUrl") or ""
    if orig_lat is not None and orig_lon is not None:
        g_mode = {"driving": "driving", "walking": "walking", "cycling": "bicycling"}.get(mode, "driving")
        dest_q = f"{clinic['lat']:.6f},{clinic['lon']:.6f}"
        params = urllib.parse.urlencode({
            "api": "1",
            "origin": f"{orig_lat:.6f},{orig_lon:.6f}",
            "destination": dest_q,
            "travelmode": g_mode,
        })
        return f"https://www.google.com/maps/dir/?{params}"
    return base_url or f"https://www.google.com/maps/search/?api=1&query={urllib.parse.quote(clinic.get('address') or clinic.get('name', ''))}"


def route_to_aastha_clinics(
    *,
    cms_payload: dict[str, Any],
    place: str = "",
    lat: float | None = None,
    lon: float | None = None,
    mode: str = "driving",
    timing_preference: str = "",
) -> dict[str, Any]:
    """Calculates live road distance & travel time to both Aastha Jammu clinics, with honest CMS offline fallback."""
    clinics = _resolve_clinic_coords(cms_payload.get("clinics") or [])
    clean_mode = mode if mode in {"driving", "walking", "cycling"} else "driving"

    cms_localities = get_live_localities()
    norm_p = re.sub(r"\s+", " ", (place or "").strip().lower())
    cms_match = None
    if norm_p:
        for loc in cms_localities:
            names = [loc["name"].lower(), *(a.lower() for a in loc.get("aliases") or [])]
            if any(n == norm_p or (len(n) >= 4 and (n in norm_p or norm_p in n)) for n in names):
                cms_match = loc
                break

    origin: dict[str, Any] | None = None
    if lat is not None and lon is not None:
        origin = {
            "lat": float(lat),
            "lon": float(lon),
            "displayName": "Your shared location",
            "provider": "browser-geolocation-optin",
            "attribution": "Coordinates provided directly by browser with your permission (not stored).",
        }
    elif place:
        origin = geocode_place_live(place)
        # Guard against out-of-state OSM homonyms for verified Jammu localities
        # (e.g. Mishriwala Faridkot Punjab 310km, Barnai Dindori MP 1606km, Raghunath Mandir Kullu/Srinagar)
        if origin and cms_match and _haversine_km(origin["lat"], origin["lon"], 32.735, 74.855) > 40.0:
            origin = None

    if origin and clinics:
        alternatives = []
        any_live_route = False
        for c in clinics:
            rt = compute_road_route_live(origin["lat"], origin["lon"], c["lat"], c["lon"], mode=clean_mode)
            if rt:
                any_live_route = True
            alternatives.append({
                "slug": c["slug"],
                "name": c["name"],
                "url": c["url"],
                "address": c["address"],
                "clinicHours": c["clinicHours"],
                "doctorHours": c["doctorHours"],
                "mapsUrl": c.get("mapsUrl") or "",
                "directionsUrl": _build_google_maps_directions_url(c, origin["lat"], origin["lon"], mode=clean_mode),
                "distanceKm": rt["distanceKm"] if rt else None,
                "durationMin": rt["durationMin"] if rt else None,
                "routeProvider": rt["provider"] if rt else None,
                "routeAttribution": rt["attribution"] if rt else "",
            })

        if any_live_route and all(a["distanceKm"] is not None for a in alternatives):
            # Sort primarily by road travel time, then road distance
            alternatives.sort(key=lambda a: (a["durationMin"], a["distanceKm"]))
            nearest = alternatives[0]
            recommended_slug = nearest["slug"]
            timing_note = ""
            if timing_preference == "evening":
                recommended_slug = "paloura"
                timing_note = "Because you prefer an evening consultation, Paloura Chowk (Dr. Cheena Langer: 6:00 PM–8:00 PM) matches your timing."
            elif timing_preference == "daytime":
                recommended_slug = "karan-nagar"
                timing_note = "Because you prefer a daytime consultation, Karan Nagar / Amphalla (Dr. Cheena Langer: 11:00 AM–3:00 PM) matches your timing."

            # Put recommended branch first for UI clarity while preserving full comparison
            alternatives.sort(key=lambda a: (0 if a["slug"] == recommended_slug else 1, a["durationMin"], a["distanceKm"]))
            return {
                "routingMode": "live_road_routing",
                "origin": {
                    "query": place or "Shared device location",
                    "displayName": origin["displayName"],
                    "geocodeProvider": origin["provider"],
                },
                "mode": clean_mode,
                "recommendedBranch": recommended_slug,
                "nearestBranchByRoad": nearest["slug"],
                "timingNote": timing_note,
                "alternatives": alternatives,
                "attribution": alternatives[0].get("routeAttribution") or origin.get("attribution", ""),
                "disclosure": "Estimated road distance and travel time from OpenStreetMap road geometry (actual travel time varies with Jammu traffic). Confirm same-day doctor availability with reception before travelling.",
            }

    # --- OFFLINE / UNAVAILABLE LIVE ROUTING FALLBACK (NEVER INVENT DISTANCES!) ---
    fallback_alts = [
        {
            "slug": c["slug"],
            "name": c["name"],
            "url": c["url"],
            "address": c["address"],
            "clinicHours": c["clinicHours"],
            "doctorHours": c["doctorHours"],
            "mapsUrl": c.get("mapsUrl") or "",
            "directionsUrl": _build_google_maps_directions_url(c),
            "distanceKm": None,
            "durationMin": None,
            "routeProvider": None,
        }
        for c in clinics
    ]
    rec_branch = (cms_match["branch"] if cms_match and cms_match["branch"] in {"paloura", "karan-nagar"} else "")
    if timing_preference == "evening":
        rec_branch = "paloura"
    elif timing_preference == "daytime":
        rec_branch = "karan-nagar"
    if rec_branch:
        fallback_alts.sort(key=lambda a: 0 if a["slug"] == rec_branch else 1)

    return {
        "routingMode": "offline_cms_fallback",
        "origin": {"query": place, "displayName": cms_match["name"] if cms_match else place, "geocodeProvider": "offline_fallback"},
        "mode": clean_mode,
        "recommendedBranch": rec_branch or "both",
        "nearestBranchByRoad": None,
        "timingNote": "",
        "cmsNote": cms_match["note"] if cms_match else "",
        "alternatives": fallback_alts,
        "disclosure": (
            "Live road distance calculation is temporarily unavailable for this location, so I will not estimate kilometres or travel minutes. "
            "Use the Google Maps links below for live turn-by-turn directions to both Jammu branches."
        ),
    }


@csrf_exempt
def serve_derma_dew_route_clinic(request):
    """POST /__derma-dew/route-clinic/ — Live geocoding + road routing to both Aastha Jammu clinics."""
    if not derma_dew_enabled(request):
        raise Http404
    if request.method != "POST":
        return JsonResponse({"error": "method_not_allowed"}, status=405)

    origin_hdr = request.headers.get("Origin", "")
    host = request.get_host()
    if origin_hdr and host not in origin_hdr:
        return JsonResponse({"error": "origin_mismatch"}, status=403)

    if request.body and len(request.body) > MAX_ROUTE_BODY_BYTES:
        return JsonResponse({"error": "payload_too_large"}, status=413)

    if not _check_ip_rate(request):
        return JsonResponse({"error": "rate_limited"}, status=429)

    try:
        body = json.loads(request.body.decode("utf-8")) if request.body else {}
    except (ValueError, UnicodeDecodeError):
        return JsonResponse({"error": "invalid_json"}, status=400)

    place = str(body.get("place") or "").strip()[:120]
    mode = str(body.get("mode") or "driving").strip().lower()
    timing = str(body.get("timingPreference") or "").strip().lower()
    preferred_branch = str(body.get("preferredBranch") or "").strip().lower()
    lat = body.get("lat")
    lon = body.get("lon")

    # Never geocode literal current-location phrases ("MY LOCATION", "NEAR ME", "HERE", "WHERE I AM")
    _current_loc_literal_re = re.compile(
        r"^(?:my\s+(?:current\s+)?location|current\s+location|where\s+i\s+am(?:\s+right\s+now)?|"
        r"near\s+me|closest\s+to\s+me|nearest\s+to\s+me|here|from\s+here|right\s+here)$",
        re.I,
    )
    if (lat is None or lon is None) and place and _current_loc_literal_re.match(place):
        cms = build_derma_dew_payload(request)
        resp = JsonResponse({
            "routingMode": "requires_browser_geolocation",
            "origin": {"query": "Current location", "displayName": "Current location", "geocodeProvider": None},
            "mode": mode,
            "recommendedBranch": preferred_branch if preferred_branch in {"paloura", "karan-nagar"} else "",
            "alternatives": cms.get("clinics") or [],
            "disclosure": (
                "To route from your current location, please tap 'Use my current location' to grant browser permission "
                "(coordinates are used once in memory and never stored), or type your Jammu locality or landmark."
            ),
        })
        resp["Cache-Control"] = "no-store"
        resp["X-Robots-Tag"] = "noindex, nofollow"
        return resp

    if lat is not None and lon is not None:
        try:
            lat = float(lat)
            lon = float(lon)
            if not (-90.0 <= lat <= 90.0 and -180.0 <= lon <= 180.0):
                return JsonResponse({"error": "invalid_coordinates"}, status=400)
        except (TypeError, ValueError):
            return JsonResponse({"error": "invalid_coordinates"}, status=400)
    else:
        lat = lon = None

    if not place and (lat is None or lon is None):
        return JsonResponse({"error": "missing_location"}, status=400)

    cms = build_derma_dew_payload(request)
    res = route_to_aastha_clinics(
        cms_payload=cms,
        place=place,
        lat=lat,
        lon=lon,
        mode=mode,
        timing_preference=timing,
    )
    if preferred_branch in {"paloura", "karan-nagar"}:
        res["preferredBranch"] = preferred_branch
    resp = JsonResponse(res)
    resp["Cache-Control"] = "no-store"
    resp["X-Robots-Tag"] = "noindex, nofollow"
    return resp
