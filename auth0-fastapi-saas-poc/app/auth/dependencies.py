from fastapi import Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.auth.jwt_validator import validate_token
from app.auth.errors import AuthError

bearer_scheme = HTTPBearer()


async def get_token_payload(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
) -> dict:
    """Extract and validate the Bearer token from the Authorization header."""
    token = credentials.credentials
    payload = await validate_token(token)
    return payload


async def get_current_user(payload: dict = Depends(get_token_payload)) -> dict:
    """Return user info from a validated token payload."""
    sub = payload.get("sub")
    if not sub:
        raise AuthError("Token missing subject (sub)", 401)
    return {
        "sub": sub,
        "email": payload.get("email", ""),
        "permissions": payload.get("permissions", []),
        "org_id": payload.get("org_id", None),
        "scope": payload.get("scope", ""),
    }
