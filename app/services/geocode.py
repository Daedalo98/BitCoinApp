# app/services/geocode.py
from typing import List

import httpx

from app.config import Settings
from app.models import GeocodeResult


async def geocode(query: str, limit: int, settings: Settings) -> List[GeocodeResult]:
    """
    Call Nominatim to geocode a text query.
    """
    params = {
        "q": query,
        "format": "json",
        "limit": limit,
    }
    headers = {"User-Agent": settings.user_agent}

    async with httpx.AsyncClient(timeout=10.0) as client:
        resp = await client.get(settings.nominatim_url, params=params, headers=headers)
        resp.raise_for_status()
        data = resp.json()

    results: List[GeocodeResult] = []
    for item in data:
        try:
            results.append(
                GeocodeResult(
                    display_name=item.get("display_name", ""),
                    lat=float(item["lat"]),
                    lon=float(item["lon"]),
                )
            )
        except (KeyError, ValueError):
            # Skip malformed entries
            continue

    return results
