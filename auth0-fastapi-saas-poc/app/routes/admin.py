from fastapi import APIRouter, Depends
from app.auth.permissions import require_permissions
from app.db.connection import get_db

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get("/users")
async def list_all_users(
    user: dict = Depends(require_permissions("admin:all"))
):
    """Demo 2: RBAC — requires admin:all permission. Data from MongoDB."""
    db = get_db()
    users = await db.users.find({}, {"_id": 0}).to_list(length=100)
    return {
        "demo": "Demo 2 - RBAC (Admin)",
        "message": "All system users retrieved from MongoDB.",
        "requestedBy": user["sub"],
        "source": "mongodb",
        "users": users,
    }


@router.get("/groups")
async def list_all_groups(
    user: dict = Depends(require_permissions("admin:all"))
):
    """Admin — requires admin:all permission. Groups from MongoDB."""
    db = get_db()
    groups = await db.groups.find({}, {"_id": 0}).to_list(length=100)
    return {
        "demo": "Demo 2 - RBAC (Admin)",
        "message": "All groups retrieved from MongoDB.",
        "requestedBy": user["sub"],
        "source": "mongodb",
        "groups": groups,
    }
