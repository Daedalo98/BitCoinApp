import httpx
from typing import List
from math import radians, sin, cos, asin, sqrt

from app.config import settings
from app.models import Store, StoreSearchResponse


def build_overpass_query(lat: float, lon: float, radius_m: int) -> str:
    # Filter: payment:bitcoin=yes
    query = f"""
    [out:json];
    (
      node
        ["payment:bitcoin"="yes"]
        (around:{radius_m},{lat},{lon});
      way
        ["payment:bitcoin"="yes"]
        (around:{radius_m},{lat},{lon});
      relation
        ["payment:bitcoin"="yes"]
        (around:{radius_m},{lat},{lon});
    );
    out center;
    """
    return query.strip()


def haversine_distance_m(lat1, lon1, lat2, lon2) -> float:
    # Earth radius in meters
    R = 6371000.0
    phi1, phi2 = radians(lat1), radians(lat2)
    dphi = radians(lat2 - lat1)
    dlambda = radians(lon2 - lon1)

    a = sin(dphi / 2) ** 2 + cos(phi1) * cos(phi2) * sin(dlambda / 2) ** 2
    c = 2 * asin(sqrt(a))
    return R * c


async def search_stores(lat: float, lon: float, radius_m: int) -> StoreSearchResponse:
    query = build_overpass_query(lat, lon, radius_m)

    async with httpx.AsyncClient(timeout=25.0) as client:
        resp = await client.post(
            settings.OVERPASS_URL,
            data={"data": query},
            headers={"User-Agent": "FLOSS bitcoin map backend"},
        )
        resp.raise_for_status()
        data = resp.json()

    elements = data.get("elements", [])
    stores: List[Store] = []

    for el in elements:
        osm_type = el.get("type")
        osm_id = el.get("id")

        if osm_type == "node":
            el_lat = el["lat"]
            el_lon = el["lon"]
        else:
            center = el.get("center")
            if not center:
                continue
            el_lat = center["lat"]
            el_lon = center["lon"]

        tags = el.get("tags", {}) or {}
        name = tags.get("name")

        dist = haversine_distance_m(lat, lon, el_lat, el_lon)

        stores.append(
            Store(
                id=f"{osm_type}/{osm_id}",
                name=name,
                lat=el_lat,
                lon=el_lon,
                osm_type=osm_type,
                distance_m=dist,
                tags=tags,
            )
        )

    stores.sort(key=lambda s: (s.distance_m or 0.0))

    return StoreSearchResponse(
        center_lat=lat,
        center_lon=lon,
        radius_m=radius_m,
        stores=stores,
    )
