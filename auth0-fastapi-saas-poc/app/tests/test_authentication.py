import pytest
from httpx import AsyncClient, ASGITransport
from unittest.mock import patch, AsyncMock
from app.main import app


MOCK_PAYLOAD = {
    "sub": "auth0|test123",
    "email": "test@example.com",
    "permissions": ["read:cloud"],
    "org_id": None,
    "scope": "read:cloud",
    "aud": "https://api.saas-poc.com",
    "iss": "https://dev-nyfx21r8hkyvskkf.us.auth0.com/",
    "gty": "authorization_code",
}


@pytest.mark.asyncio
async def test_public_endpoint():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/public")
    assert response.status_code == 200
    assert "public" in response.json()["message"].lower()


@pytest.mark.asyncio
async def test_health_endpoint():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


@pytest.mark.asyncio
async def test_protected_endpoint_no_token():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/profile")
    assert response.status_code == 403  # No auth header → HTTPBearer returns 403


@pytest.mark.asyncio
async def test_protected_endpoint_with_valid_token():
    with patch("app.auth.dependencies.validate_token", new=AsyncMock(return_value=MOCK_PAYLOAD)):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            response = await client.get(
                "/profile", headers={"Authorization": "Bearer mock.token.value"}
            )
    assert response.status_code == 200
    assert response.json()["user"]["sub"] == "auth0|test123"
