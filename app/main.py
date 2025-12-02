from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from typing import List

from app.config import settings
from app.models import GeocodeResult, StoreSearchResponse
from app.services.geocode import geocode
from app.services.stores import search_stores


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Backend for a fully open-source Bitcoin-accepting stores map",
)

# CORS: open for dev, tighten in production
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health():
    return {"status": "ok", "version": settings.APP_VERSION}


@app.get("/geocode", response_model=List[GeocodeResult])
async def geocode_endpoint(
    query: str = Query(..., min_length=2, description="Location string, e.g. 'Torino, Italy'"),
    limit: int = Query(5, ge=1, le=10),
):
    try:
        return await geocode(query=query, limit=limit)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Nominatim error: {e}")


@app.get("/stores", response_model=StoreSearchResponse)
async def stores_endpoint(
    lat: float = Query(..., ge=-90, le=90),
    lon: float = Query(..., ge=-180, le=180),
    radius_m: int = Query(5000, ge=100, le=50000),
):
    try:
        return await search_stores(lat=lat, lon=lon, radius_m=radius_m)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Overpass error: {e}")
