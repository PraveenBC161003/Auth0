from fastapi import APIRouter, Depends
from app.auth.permissions import require_permissions
from app.db.connection import get_db

router = APIRouter(prefix="/reports", tags=["Reports"])


@router.get("")
async def get_reports(
    user: dict = Depends(require_permissions("read:reports"))
):
    """Demo 2: RBAC — requires read:reports permission. Data from MongoDB."""
    db = get_db()
    logs = await db.logs.find({}, {"_id": 0}).to_list(length=100)
    return {
        "demo": "Demo 2 - RBAC",
        "message": "Audit logs retrieved from MongoDB.",
        "user": user["sub"],
        "source": "mongodb",
        "logs": logs,
    }
