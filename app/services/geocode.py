import httpx
from typing import List

from app.config import settings
from app.models import GeocodeResult


async def geocode(query: str, limit: int = 5) -> List[GeocodeResult]:
    params = {
        "q": query,
        "format": "jsonv2",
        "limit": limit,
        "addressdetails": 0,
    }

    headers = {
        # Nominatim usage policy: always set a meaningful User-Agent
        "User-Agent": f"{settings.APP_NAME}/{settings.APP_VERSION} (FLOSS bitcoin map)",
    }

    async with httpx.AsyncClient(timeout=10.0) as client:
        resp = await client.get(settings.NOMINATIM_URL, params=params, headers=headers)
        resp.raise_for_status()
        data = resp.json()

    results: List[GeocodeResult] = []
    for item in data:
        results.append(
            GeocodeResult(
                display_name=item.get("display_name", ""),
                lat=float(item["lat"]),
                lon=float(item["lon"]),
            )
        )
    return results
