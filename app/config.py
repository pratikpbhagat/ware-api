from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg2://wareapi:wareapi@localhost:5432/wareapi"

    jwt_secret_key: str = "change-me-to-a-random-secret"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_minutes: int = 10080

    storage_backend: str = "local"
    local_media_root: str = "./media"
    local_media_url_prefix: str = "/media"

    s3_bucket: str = ""
    s3_region: str = "us-east-1"
    s3_endpoint_url: str = ""
    s3_access_key_id: str = ""
    s3_secret_access_key: str = ""
    s3_public_url_base: str = ""

    max_upload_size_mb: int = 25


@lru_cache
def get_settings() -> Settings:
    return Settings()
