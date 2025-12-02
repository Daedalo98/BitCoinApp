# app/models.py
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str = Field(..., example="ok")
    version: str = Field(..., example="0.1.0")


class GeocodeResult(BaseModel):
    display_name: str = Field(..., example="Torino, Piemonte, Italia")
    lat: float = Field(..., example=45.0703)
    lon: float = Field(..., example=7.6869)


class Store(BaseModel):
    id: str = Field(..., example="node/123456789")
    name: Optional[str] = Field(None, example="Bitcoin Cafe")
    lat: float = Field(..., example=45.071)
    lon: float = Field(..., example=7.692)
    osm_type: str = Field(..., example="node")
    distance_m: float = Field(..., example=180.5)
    tags: Dict[str, Any] = Field(default_factory=dict)


class StoresResponse(BaseModel):
    center_lat: float
    center_lon: float
    radius_m: int
    stores: List[Store]
