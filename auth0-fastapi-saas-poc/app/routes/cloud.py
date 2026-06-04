from fastapi import APIRouter, Depends
from app.auth.permissions import require_permissions
from app.db.connection import get_db

router = APIRouter(prefix="/cloud", tags=["Cloud"])


@router.get("")
async def list_cloud_resources(
    user: dict = Depends(require_permissions("read:cloud"))
):
    """Demo 2: RBAC — requires read:cloud permission. Data from MongoDB."""
    db = get_db()
    controls = await db.controls.find({}, {"_id": 0}).to_list(length=100)
    return {
        "demo": "Demo 2 - RBAC",
        "message": "Cloud controls retrieved from MongoDB.",
        "user": user["sub"],
        "source": "mongodb",
        "controls": controls,
    }


@router.post("")
async def create_cloud_resource(
    user: dict = Depends(require_permissions("write:cloud"))
):
    """Demo 2: RBAC — requires write:cloud permission. Writes to MongoDB."""
    db = get_db()
    new_doc = {
        "_id": f"ctrl-{await db.controls.count_documents({}) + 1:03d}",
        "name": "New Control",
        "type": "custom",
        "region": "us-east-1",
        "status": "active",
        "tenant_id": user.get("org_id", "personal"),
    }
    await db.controls.insert_one(new_doc)
    new_doc.pop("_id")
    return {
        "demo": "Demo 2 - RBAC",
        "message": "Cloud control created in MongoDB.",
        "source": "mongodb",
        "user": user["sub"],
        "control": new_doc,
    }
