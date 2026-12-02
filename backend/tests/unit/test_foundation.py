import httpx
import pytest
from pydantic import ValidationError

from app.core.config import Settings
from app.main import create_app


def test_settings_require_explicit_origins() -> None:
    with pytest.raises(ValidationError):
        Settings(cors_origins=["*"])


async def test_public_docs_and_request_limits() -> None:
    app = create_app(Settings(max_request_bytes=16))
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://test"
    ) as client:
        assert (await client.get("/docs")).status_code == 200
        assert "/health" in (await client.get("/openapi.json")).json()["paths"]
        response = await client.post("/api/v1/opportunities", content="a" * 17)
        assert response.status_code == 413
        assert response.json()["error"]["code"] == "body_too_large"


async def test_unexpected_failures_hide_private_error_details(caplog) -> None:
    app = create_app(Settings())

    @app.get("/test-error", include_in_schema=False)
    async def fail() -> None:
        raise RuntimeError("private error details")

    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://test"
    ) as client:
        response = await client.get("/test-error")

    assert response.status_code == 500
    assert response.json()["error"]["code"] == "internal_error"
    assert "RuntimeError" in caplog.text
    assert "private error details" not in response.text + caplog.text
