from fastapi import APIRouter, Depends
from app.auth.dependencies import get_current_user

router = APIRouter(prefix="/profile", tags=["Profile"])


@router.get("")
async def get_profile(user: dict = Depends(get_current_user)):
    """Demo 1: Protected endpoint — requires a valid Auth0 JWT."""
    return {
        "message": "This is a protected endpoint. Authentication required.",
        "demo": "Demo 1 - Public vs Protected",
        "user": {
            "sub": user["sub"],
            "email": user["email"],
            "org_id": user["org_id"],
            "permissions": user["permissions"],
        },
    }
