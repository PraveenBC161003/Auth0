from fastapi import APIRouter, Depends
from app.auth.permissions import require_permissions
from app.db.connection import get_db

router = APIRouter(prefix="/database", tags=["Database"])


@router.get("")
async def list_databases(
    user: dict = Depends(require_permissions("read:database"))
):
    """Demo 2: RBAC — requires read:database permission. Data from MongoDB."""
    db = get_db()
    instances = await db.db_instances.find({}, {"_id": 0}).to_list(length=100)
    return {
        "demo": "Demo 2 - RBAC",
        "message": "Database instances retrieved from MongoDB.",
        "user": user["sub"],
        "source": "mongodb",
        "databases": instances,
    }


@router.post("")
async def create_database(
    user: dict = Depends(require_permissions("write:database"))
):
    """Demo 2: RBAC — requires write:database permission. Writes to MongoDB."""
    db = get_db()
    new_doc = {
        "_id": f"db-{await db.db_instances.count_documents({}) + 1:03d}",
        "name": "new-db",
        "engine": "PostgreSQL",
        "version": "15.2",
        "status": "provisioning",
        "size": "db.t3.medium",
        "tenant_id": user.get("org_id", "personal"),
    }
    await db.db_instances.insert_one(new_doc)
    new_doc.pop("_id")
    return {
        "demo": "Demo 2 - RBAC",
        "message": "Database instance created in MongoDB.",
        "source": "mongodb",
        "user": user["sub"],
        "database": new_doc,
    }
