from pydantic import BaseModel
from typing import Optional


class Tenant(BaseModel):
    org_id: str
    name: str
    plan: str
    region: str
    admin_email: str
