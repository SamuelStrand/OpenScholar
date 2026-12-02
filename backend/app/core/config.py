from urllib.parse import urlsplit

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore", hide_input_in_errors=True)

    database_url: str = "postgresql+asyncpg://openscholar:openscholar@127.0.0.1:5432/openscholar"
    cors_origins: list[str] = []
    max_request_bytes: int = 65_536
    # Community submissions accepted per client within the window.
    submission_rate_limit: int = 10
    submission_rate_window_seconds: int = 3_600
    # Read the client address from this header only when a trusted proxy sets it.
    client_ip_header: str | None = None

    @field_validator("database_url")
    @classmethod
    def require_async_postgres(cls, value: str) -> str:
        if not value.startswith("postgresql+asyncpg://"):
            raise ValueError("Use a postgresql+asyncpg database URL")
        return value

    @field_validator("cors_origins")
    @classmethod
    def validate_origins(cls, values: list[str]) -> list[str]:
        for value in values:
            url = urlsplit(value)
            if (
                url.scheme not in {"http", "https"}
                or not url.hostname
                or url.username is not None
                or url.path
                or url.query
                or url.fragment
            ):
                raise ValueError("CORS entries must be explicit HTTP(S) origins")
        return values
