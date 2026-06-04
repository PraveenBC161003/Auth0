from __future__ import annotations

import pytest
from httpx import AsyncClient, ASGITransport
from unittest.mock import patch, AsyncMock
from app.main import app


def make_payload(org_id: str | None) -> dict:
    return {
        "sub": "auth0|tenant-test",
        "email": "user@tenant.com",
        "permissions": [],
        "org_id": org_id,
        "scope": "",
        "gty": "authorization_code",
    }


@pytest.mark.asyncio
async def test_known_tenant_resolved():
    payload = make_payload("org_acme")
    with patch("app.auth.dependencies.validate_token", new=AsyncMock(return_value=payload)):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            response = await client.get("/accounts", headers={"Authorization": "Bearer mock.token"})
    assert response.status_code == 200
    assert response.json()["tenant"]["name"] == "Acme Corp"


@pytest.mark.asyncio
async def test_unknown_tenant_returns_403():
    payload = make_payload("org_unknown_xyz")
    with patch("app.auth.dependencies.validate_token", new=AsyncMock(return_value=payload)):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            response = await client.get("/accounts", headers={"Authorization": "Bearer mock.token"})
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_no_org_returns_personal_tenant():
    payload = make_payload(None)
    with patch("app.auth.dependencies.validate_token", new=AsyncMock(return_value=payload)):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            response = await client.get("/accounts", headers={"Authorization": "Bearer mock.token"})
    assert response.status_code == 200
    assert response.json()["tenant"]["org_id"] is None
