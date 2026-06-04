from fastapi import APIRouter, Depends
from app.auth.dependencies import get_token_payload
from app.auth.m2m import validate_m2m_token
from app.auth.permissions import require_permissions

router = APIRouter(prefix="/workload", tags=["Workload (M2M)"])


@router.get("")
async def get_workload_status(
    payload: dict = Depends(get_token_payload),
):
    """Demo 6: M2M — endpoint accessible only with a machine token."""
    await validate_m2m_token(payload)
    return {
        "demo": "Demo 6 - M2M",
        "message": "Workload status retrieved via M2M token.",
        "client_id": payload.get("sub"),
        "workloads": [
            {"id": "wl-001", "status": "running", "type": "batch-job"},
            {"id": "wl-002", "status": "queued", "type": "data-sync"},
        ],
    }
