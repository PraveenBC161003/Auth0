"""
Mock tenant store — simulates a database of tenants mapped to Auth0 org_ids.
In production, this would be replaced by a real database lookup.
"""

from app.tenancy.models import Tenant

MOCK_TENANTS: dict[str, Tenant] = {
    "org_acme": Tenant(
        org_id="org_acme",
        name="Acme Corp",
        plan="enterprise",
        region="us-east-1",
        admin_email="admin@acme.com",
    ),
    "org_globex": Tenant(
        org_id="org_globex",
        name="Globex Inc",
        plan="pro",
        region="eu-west-1",
        admin_email="admin@globex.com",
    ),
    "org_initech": Tenant(
        org_id="org_initech",
        name="Initech Ltd",
        plan="starter",
        region="ap-southeast-1",
        admin_email="admin@initech.com",
    ),
}
