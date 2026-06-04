from __future__ import annotations

import time
import httpx
from jose import jwt, JWTError
from app.config import get_settings
from app.auth.errors import AuthError

settings = get_settings()
_jwks_cache: dict | None = None
_jwks_fetched_at: float = 0.0
_JWKS_TTL: int = 86400  # re-fetch every 24 hours


async def get_jwks() -> dict:
    """
    Fetch and cache Auth0's JSON Web Key Set (JWKS).

    Why TTL matters:
    Auth0 automatically rotates its signing keys. Without a TTL, the cache
    never refreshes — so after a key rotation every token fails with
    "Unable to find appropriate key" until the server restarts.

    The 24-hour TTL ensures the cache stays fresh after any key rotation.
    """
    global _jwks_cache, _jwks_fetched_at
    now = time.time()

    if _jwks_cache is None or (now - _jwks_fetched_at) > _JWKS_TTL:
        async with httpx.AsyncClient() as client:
            response = await client.get(settings.jwks_uri)
            response.raise_for_status()
            _jwks_cache = response.json()
            _jwks_fetched_at = now  # record exactly when we fetched

    return _jwks_cache


def get_rsa_key(jwks: dict, token: str) -> dict:
    """
    Match the token's 'kid' header against the available keys in JWKS.

    Auth0 JWTs carry a 'kid' (Key ID) in their header that identifies
    which public key was used to sign them. We find that key in the JWKS
    and return just the fields python-jose needs for RS256 verification.
    """
    try:
        unverified_header = jwt.get_unverified_header(token)
    except JWTError:
        raise AuthError("Unable to parse token header", 401)

    for key in jwks.get("keys", []):
        if key.get("kid") == unverified_header.get("kid"):
            return {
                "kty": key["kty"],
                "kid": key["kid"],
                "use": key["use"],
                "n":   key["n"],
                "e":   key["e"],
            }

    raise AuthError("Unable to find appropriate key", 401)


async def validate_token(token: str) -> dict:
    """
    Fully validate an Auth0 access token.

    Steps:
    1. Fetch JWKS (cached, refreshed every 24h)
    2. Find the RSA key matching the token's kid
    3. Decode and verify — checks signature, expiry, audience, and issuer
    4. Return the decoded payload (sub, permissions, org_id, etc.)
    """
    jwks = await get_jwks()
    rsa_key = get_rsa_key(jwks, token)

    try:
        payload = jwt.decode(
            token,
            rsa_key,
            algorithms=settings.algorithms,        # RS256
            audience=settings.auth0_api_audience,  # must match Auth0 API Identifier
            issuer=settings.issuer,                # https://<domain>/ (trailing slash required)
        )
        return payload

    except jwt.ExpiredSignatureError:
        raise AuthError("Token has expired", 401)
    except jwt.JWTClaimsError:
        raise AuthError("Invalid claims: check audience and issuer", 401)
    except JWTError:
        raise AuthError("Unable to parse token", 401)