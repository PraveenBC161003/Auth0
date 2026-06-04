import pytest
from httpx import AsyncClient, ASGITransport
from unittest.mock import patch, AsyncMock
from app.main import app


def make_payload(permissions: list) -> dict:
    return {
        "sub": "auth0|rbac-test",
        "email": "rbac@example.com",
        "permissions": permissions,
        "org_id": None,
        "scope": " ".join(permissions),
        "gty": "authorization_code",
    }


@pytest.mark.asyncio
async def test_cloud_read_with_permission():
    payload = make_payload(["read:cloud"])
    with patch("app.auth.dependencies.validate_token", new=AsyncMock(return_value=payload)):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            response = await client.get("/cloud", headers={"Authorization": "Bearer mock.token"})
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_cloud_read_without_permission():
    payload = make_payload(["read:database"])  # wrong permission
    with patch("app.auth.dependencies.validate_token", new=AsyncMock(return_value=payload)):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            response = await client.get("/cloud", headers={"Authorization": "Bearer mock.token"})
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_admin_endpoint_requires_admin_all():
    payload = make_payload(["read:cloud", "read:database"])
    with patch("app.auth.dependencies.validate_token", new=AsyncMock(return_value=payload)):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            response = await client.get("/admin/users", headers={"Authorization": "Bearer mock.token"})
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_admin_endpoint_with_admin_all():
    payload = make_payload(["admin:all"])
    with patch("app.auth.dependencies.validate_token", new=AsyncMock(return_value=payload)):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            response = await client.get("/admin/users", headers={"Authorization": "Bearer mock.token"})
    assert response.status_code == 200
