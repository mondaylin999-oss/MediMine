"""Healthcare finder with a configurable provider. Never invents facilities.
Coordinates are used only for the query and are not stored or logged."""
import math

import httpx
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db.session import get_db
from app.models import HealthcareFacility

router = APIRouter(prefix="/healthcare", tags=["healthcare"])
CATEGORIES = {"hospital", "clinic", "pharmacy", "laboratory", "doctor", "specialist"}
OSM_TAGS = {"hospital": ['amenity="hospital"'], "clinic": ['amenity="clinic"'], "pharmacy": ['amenity="pharmacy"'],
            "laboratory": ['healthcare="laboratory"'], "doctor": ['amenity="doctors"'], "specialist": ['healthcare:speciality']}


def haversine_km(lat1, lon1, lat2, lon2) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = math.radians(lat2 - lat1), math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def _directions(lat, lng, dlat, dlng) -> str:
    return f"https://www.openstreetmap.org/directions?route={lat:.5f}%2C{lng:.5f}%3B{dlat:.6f}%2C{dlng:.6f}"


def _verified_local(db, lat, lng, radius_km, category):
    q = select(HealthcareFacility).where(HealthcareFacility.verified.is_(True))
    if category:
        q = q.where(HealthcareFacility.category == category)
    out = []
    for f in db.scalars(q):
        d = haversine_km(lat, lng, f.latitude, f.longitude)
        if d <= radius_km:
            out.append({"name": f.name, "category": f.category, "latitude": f.latitude, "longitude": f.longitude,
                        "distance_km": round(d, 2), "address": f.address, "phone": f.phone, "opening_hours": f.opening_hours,
                        "is_emergency": f.is_emergency, "verified": True, "data_source": f.data_source,
                        "directions_url": _directions(lat, lng, f.latitude, f.longitude)})
    return out


def _osm_category(t: dict) -> str:
    amenity = t.get("amenity")
    if amenity in ("hospital", "clinic", "pharmacy"):
        return amenity
    if amenity == "doctors":
        return "doctor"
    if t.get("healthcare") == "laboratory":
        return "laboratory"
    return "specialist" if "healthcare:speciality" in t else "clinic"


def _osm(lat, lng, radius_km, category):
    s = get_settings()
    cats = [category] if category else ["hospital", "clinic", "pharmacy", "doctor"]
    parts = []
    for c in cats:
        for tag in OSM_TAGS[c]:
            parts.append(f'nwr[{tag}](around:{int(radius_km * 1000)},{lat},{lng});')
    query = f"[out:json][timeout:15];({''.join(parts)});out center 60;"
    r = httpx.post(s.overpass_url, data={"data": query}, timeout=20, headers={"User-Agent": "MediMind/0.1"})
    r.raise_for_status()
    out = []
    for el in r.json().get("elements", []):
        t = el.get("tags", {})
        la, lo = el.get("lat") or el.get("center", {}).get("lat"), el.get("lon") or el.get("center", {}).get("lon")
        if la is None or not t.get("name"):
            continue
        cat = _osm_category(t)
        if category and cat != category:
            continue
        out.append({"name": t.get("name"), "name_my": t.get("name:my"), "category": cat, "latitude": la, "longitude": lo,
                    "distance_km": round(haversine_km(lat, lng, la, lo), 2),
                    "address": ", ".join(v for k, v in t.items() if k.startswith("addr:")) or None,
                    "phone": t.get("phone") or t.get("contact:phone"), "opening_hours": t.get("opening_hours"),
                    "is_emergency": t.get("emergency") == "yes", "verified": False,
                    "data_source": "OpenStreetMap contributors (ODbL) — community data, not verified by MediMind",
                    "directions_url": _directions(lat, lng, la, lo)})
    return out


@router.get("/nearby")
def nearby(lat: float = Query(..., ge=-90, le=90), lng: float = Query(..., ge=-180, le=180),
           radius_km: float = Query(5, gt=0, le=50), category: str | None = None, db: Session = Depends(get_db)):
    if category and category not in CATEGORIES:
        raise HTTPException(422, "Unknown category")
    provider = get_settings().maps_provider
    results = _verified_local(db, lat, lng, radius_km, category)
    message = None
    if provider == "osm":
        try:
            results += _osm(lat, lng, radius_km, category)
        except Exception:
            message = "The map data provider is unavailable right now. Showing only MediMind-verified facilities."
    elif not results:
        message = ("No healthcare facility data is configured for this area. MediMind does not invent facilities. "
                   "Set MAPS_PROVIDER=osm or add verified facilities.")
    results.sort(key=lambda x: (not x["is_emergency"], x["distance_km"]))
    return {"provider": provider, "live": provider == "osm" and message is None, "results": results[:60], "message": message,
            "notice": "Always confirm opening hours and services by phone. In an emergency, call your local emergency number."}


@router.get("/geocode")
def geocode(q: str = Query(..., min_length=2, max_length=200)):
    if get_settings().maps_provider != "osm":
        return {"results": [], "message": "Manual location search requires MAPS_PROVIDER=osm."}
    try:
        r = httpx.get("https://nominatim.openstreetmap.org/search", params={"q": q, "format": "json", "limit": 5},
                      headers={"User-Agent": "MediMind/0.1"}, timeout=10)
        r.raise_for_status()
        return {"results": [{"label": x["display_name"], "lat": float(x["lat"]), "lng": float(x["lon"])} for x in r.json()]}
    except Exception:
        return {"results": [], "message": "Location search is unavailable right now."}
