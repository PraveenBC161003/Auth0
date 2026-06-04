from fastapi import APIRouter, Depends
from app.auth.dependencies import get_current_user
from app.tenancy.account_resolver import resolve_tenant
from app.db.connection import get_db

router = APIRouter(prefix="/accounts", tags=["Accounts / Multi-Tenancy"])


@router.get("")
async def get_account_info(user: dict = Depends(get_current_user)):
    """Demo 3: Multi-tenancy — resolves tenant from org_id in token."""
    tenant = resolve_tenant(user.get("org_id"))
    db = get_db()
    org_id = user.get("org_id")
    org_doc = None
    if org_id:
        org_doc = await db.organizations.find_one({"_id": org_id}, {"_id": 0})
    return {
        "demo": "Demo 3 - Multi-Tenancy",
        "message": "Tenant account resolved from JWT org_id.",
        "user": user["sub"],
        "source": "mongodb",
        "tenant": tenant,
        "organization": org_doc,
    }
