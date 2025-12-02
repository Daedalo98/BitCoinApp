# app/config.py
import os
from functools import lru_cache
from pydantic import BaseModel


class Settings(BaseModel):
    app_name: str = "Bitcoin Open Map"
    version: str = "0.1.0"

    nominatim_url: str = os.getenv(
        "NOMINATIM_URL",
        "https://nominatim.openstreetmap.org/search",
    )
    overpass_url: str = os.getenv(
        "OVERPASS_URL",
        "https://overpass-api.de/api/interpreter",
    )

    # Overpass / Nominatim like a decent User-Agent
    user_agent: str = os.getenv(
        "HTTP_USER_AGENT",
        "bitcoin-open-map/0.1.0 (self-hosted; contact: you@example.com)",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
