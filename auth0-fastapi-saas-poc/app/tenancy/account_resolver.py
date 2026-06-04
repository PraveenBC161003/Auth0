from __future__ import annotations

from app.tenancy.mock_store import MOCK_TENANTS
from app.tenancy.models import Tenant
from app.auth.errors import AuthError


def resolve_tenant(org_id: str | None) -> dict:
    """
    Resolve tenant details from the org_id claim in the Auth0 JWT.
    Auth0 Organizations embed the org_id into the access token automatically.
    """
    if not org_id:
        return {
            "org_id": None,
            "name": "Personal / No Organization",
            "plan": "free",
            "region": "global",
            "admin_email": "n/a",
        }

    tenant = MOCK_TENANTS.get(org_id)
    if not tenant:
        raise AuthError(f"Unknown organization: {org_id}", 403)

    return tenant.model_dump()
