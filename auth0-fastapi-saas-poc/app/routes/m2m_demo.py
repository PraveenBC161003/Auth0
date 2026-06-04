from fastapi import APIRouter
from app.auth.m2m import get_m2m_token

router = APIRouter(prefix="/m2m-demo", tags=["M2M Demo"])


@router.get("/token")
async def fetch_m2m_token():
    """
    Demo 6: M2M — fetches a client_credentials token from Auth0.
    In production, services call this internally. Exposed here for demo purposes.
    """
    token = await get_m2m_token()
    # Only return a prefix — never expose the full token in a real API response
    return {
        "demo": "Demo 6 - M2M",
        "message": "M2M token obtained via client_credentials grant.",
        "token_preview": token[:40] + "...",
        "grant_type": "client_credentials",
    }
