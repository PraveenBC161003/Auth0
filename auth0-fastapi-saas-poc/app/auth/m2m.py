import httpx
from app.config import get_settings
from app.auth.errors import AuthError

settings = get_settings()

_m2m_token_cache: dict = {"token": None, "expires_at": 0}


async def get_m2m_token() -> str:
    """Obtain a machine-to-machine access token using the client credentials flow."""
    import time

    if _m2m_token_cache["token"] and time.time() < _m2m_token_cache["expires_at"]:
        return _m2m_token_cache["token"]

    payload = {
        "client_id": settings.auth0_m2m_client_id,
        "client_secret": settings.auth0_m2m_client_secret,
        "audience": settings.auth0_api_audience,
        "grant_type": "client_credentials",
    }

    async with httpx.AsyncClient() as client:
        response = await client.post(settings.token_url, json=payload)
        if response.status_code != 200:
            raise AuthError("Failed to obtain M2M token", 500)
        data = response.json()

    import time
    _m2m_token_cache["token"] = data["access_token"]
    _m2m_token_cache["expires_at"] = time.time() + data.get("expires_in", 86400) - 60

    return data["access_token"]


async def validate_m2m_token(payload: dict) -> dict:
    """Validate that a token was issued via client_credentials (M2M) grant."""
    grant_type = payload.get("gty", "")
    if grant_type != "client-credentials":
        raise AuthError("Not a machine-to-machine token", 403)
    return payload
