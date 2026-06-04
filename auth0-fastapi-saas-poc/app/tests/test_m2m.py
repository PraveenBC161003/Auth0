from __future__ import annotations

import pytest
from httpx import AsyncClient, ASGITransport
from unittest.mock import patch, AsyncMock
from app.main import app


M2M_PAYLOAD = {
    "sub": "client-id@clients",
    "permissions": ["read:cloud", "write:cloud"],
    "org_id": None,
    "email": "",
    "scope": "read:cloud write:cloud",
    "gty": "client-credentials",
    "aud": "https://api.saas-poc.com",
}

USER_PAYLOAD = {
    "sub": "auth0|human-user",
    "permissions": ["read:cloud"],
    "org_id": None,
    "email": "user@example.com",
    "scope": "read:cloud",
    "gty": "authorization_code",
}


@pytest.mark.asyncio
async def test_workload_endpoint_accepts_m2m_token():
    with patch("app.auth.dependencies.validate_token", new=AsyncMock(return_value=M2M_PAYLOAD)):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            response = await client.get("/workload", headers={"Authorization": "Bearer mock.m2m.token"})
    assert response.status_code == 200
    assert response.json()["demo"] == "Demo 6 - M2M"


@pytest.mark.asyncio
async def test_workload_endpoint_rejects_user_token():
    with patch("app.auth.dependencies.validate_token", new=AsyncMock(return_value=USER_PAYLOAD)):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            response = await client.get("/workload", headers={"Authorization": "Bearer mock.user.token"})
    assert response.status_code == 403
