from pydantic import BaseModel
from typing import List, Optional, Dict, Any


class GeocodeResult(BaseModel):
    display_name: str
    lat: float
    lon: float


class Store(BaseModel):
    id: str
    name: Optional[str]
    lat: float
    lon: float
    osm_type: str               # node | way | relation
    distance_m: Optional[float] = None
    tags: Dict[str, Any]        # raw OSM tags (for transparency)


class StoreSearchResponse(BaseModel):
    center_lat: float
    center_lon: float
    radius_m: int
    stores: List[Store]
