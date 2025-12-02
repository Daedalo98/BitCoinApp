# app/services/stores.py
import math
from typing import List, Dict, Any

import httpx

from app.config import Settings
from app.models import Store, StoresResponse


def _haversine_distance_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Return distance in meters between two WGS84 points."""
    R = 6371000.0  # Earth radius in meters
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lambda = math.radians(lon2 - lon1)

    a = (
        math.sin(d_phi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(d_lambda / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c


def _build_overpass_query(lat: float, lon: float, radius_m: int) -> str:
    """
    Build an Overpass QL query that finds nodes/ways/relations
    with payment:bitcoin=yes around (lat, lon) within radius_m meters.
    """
    query = f"""
    [out:json][timeout:25];
    (
      node["payment:bitcoin"="yes"](around:{radius_m},{lat},{lon});
      way["payment:bitcoin"="yes"](around:{radius_m},{lat},{lon});
      relation["payment:bitcoin"="yes"](around:{radius_m},{lat},{lon});
    );
    out center tags;
    """
    return query.strip()


async def search_stores(
    lat: float, lon: float, radius_m: int, settings: Settings
) -> StoresResponse:
    query = _build_overpass_query(lat, lon, radius_m)
    headers = {"User-Agent": settings.user_agent}

    async with httpx.AsyncClient(timeout=30.0) as client:
        resp = await client.post(
            settings.overpass_url,
            data={"data": query},
            headers=headers,
        )
        resp.raise_for_status()
        data = resp.json()

    elements: List[Dict[str, Any]] = data.get("elements", [])
    stores: List[Store] = []

    for el in elements:
        el_type = el.get("type")  # node/way/relation
        el_id = el.get("id")
        tags: Dict[str, Any] = el.get("tags", {})

        # Get coordinates: nodes have lat/lon; ways/relations may have "center"
        if "lat" in el and "lon" in el:
            lat_el = float(el["lat"])
            lon_el = float(el["lon"])
        elif "center" in el and "lat" in el["center"] and "lon" in el["center"]:
            lat_el = float(el["center"]["lat"])
            lon_el = float(el["center"]["lon"])
        else:
            # skip elements without coordinates
            continue

        distance_m = _haversine_distance_m(lat, lon, lat_el, lon_el)
        store_id = f"{el_type}/{el_id}" if el_type and el_id is not None else str(
            el_id
        )
        name = tags.get("name")

        stores.append(
            Store(
                id=store_id,
                name=name,
                lat=lat_el,
                lon=lon_el,
                osm_type=el_type or "unknown",
                distance_m=distance_m,
                tags=tags,
            )
        )

    # Sort stores by distance
    stores.sort(key=lambda s: s.distance_m)

    return StoresResponse(
        center_lat=lat,
        center_lon=lon,
        radius_m=radius_m,
        stores=stores,
    )
