# app/main.py
from typing import List

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from app.config import Settings, get_settings
from app.models import GeocodeResult, HealthResponse, StoresResponse
from app.services.geocode import geocode as geocode_service
from app.services.stores import search_stores as search_stores_service

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version=settings.version,
    description="Backend for Bitcoin Open Map (Nominatim + Overpass).",
)

# CORS for local dev & self-hosting
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # you can tighten this later
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    return HealthResponse(status="ok", version=settings.version)


@app.get("/geocode", response_model=List[GeocodeResult])
async def geocode_endpoint(
    query: str = Query(..., description="Location text, e.g. 'Torino, Italy'"),
    limit: int = Query(
        5,
        ge=1,
        le=10,
        description="Maximum number of results (1-10).",
    ),
    cfg: Settings = Depends(get_settings),
) -> List[GeocodeResult]:
    try:
        results = await geocode_service(query=query, limit=limit, settings=cfg)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Nominatim error: {e}")
    return results


@app.get("/stores", response_model=StoresResponse)
async def stores_endpoint(
    lat: float = Query(..., description="Center latitude"),
    lon: float = Query(..., description="Center longitude"),
    radius_m: int = Query(
        5000,
        ge=100,
        le=50000,
        description="Search radius in meters (100-50000).",
    ),
    cfg: Settings = Depends(get_settings),
) -> StoresResponse:
    try:
        result = await search_stores_service(
            lat=lat,
            lon=lon,
            radius_m=radius_m,
            settings=cfg,
        )
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Overpass error: {e}")
    return result
