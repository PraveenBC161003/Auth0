from fastapi import APIRouter

router = APIRouter(tags=["Public"])


@router.get("/health")
async def health():
    """Public health check — no auth required."""
    return {"status": "ok", "service": "auth0-fastapi-saas-poc"}


@router.get("/public")
async def public_endpoint():
    """Demo 1: Public endpoint — accessible without any token."""
    return {
        "message": "This is a public endpoint. No authentication required.",
        "demo": "Demo 1 - Public vs Protected"
    }
