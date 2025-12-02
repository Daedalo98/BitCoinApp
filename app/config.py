from pydantic_settings import BaseSettings
from pydantic import AnyHttpUrl


class Settings(BaseSettings):
    # Public OSM endpoints by default; can be overridden by self-hosted services.
    NOMINATIM_URL: AnyHttpUrl = "https://nominatim.openstreetmap.org/search"
    OVERPASS_URL: AnyHttpUrl = "https://overpass-api.de/api/interpreter"

    # App metadata
    APP_NAME: str = "Bitcoin Open Map Backend"
    APP_VERSION: str = "0.1.0"

    class Config:
        env_file = ".env"


settings = Settings()
