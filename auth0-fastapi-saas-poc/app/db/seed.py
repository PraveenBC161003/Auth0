from __future__ import annotations

"""Seed script — idempotent (only inserts when collection is empty)."""

from datetime import datetime, timezone
from app.db.connection import get_db


CONTROLS = [
    {"_id": "ctrl-001", "name": "Firewall Policy", "type": "security", "region": "us-east-1", "status": "active", "tenant_id": "org_acme", "created_at": "2026-01-10"},
    {"_id": "ctrl-002", "name": "Encryption at Rest", "type": "data", "region": "us-west-2", "status": "active", "tenant_id": "org_acme", "created_at": "2026-01-15"},
    {"_id": "ctrl-003", "name": "MFA Enforcement", "type": "identity", "region": "global", "status": "active", "tenant_id": "org_globex", "created_at": "2026-02-01"},
    {"_id": "ctrl-004", "name": "DDoS Protection", "type": "network", "region": "eu-west-1", "status": "inactive", "tenant_id": "org_globex", "created_at": "2026-02-14"},
    {"_id": "ctrl-005", "name": "SIEM Integration", "type": "monitoring", "region": "us-east-1", "status": "active", "tenant_id": "org_initech", "created_at": "2026-03-05"},
    {"_id": "ctrl-006", "name": "IAM Role Boundary", "type": "identity", "region": "us-east-2", "status": "active", "tenant_id": "org_initech", "created_at": "2026-03-20"},
]

DB_INSTANCES = [
    {"_id": "db-001", "name": "production-db", "engine": "PostgreSQL", "version": "15.2", "status": "running", "size": "db.r6g.large", "tenant_id": "org_acme"},
    {"_id": "db-002", "name": "analytics-db", "engine": "MySQL", "version": "8.0", "status": "running", "size": "db.m6g.medium", "tenant_id": "org_acme"},
    {"_id": "db-003", "name": "cache-store", "engine": "Redis", "version": "7.2", "status": "running", "size": "cache.r7g.large", "tenant_id": "org_globex"},
    {"_id": "db-004", "name": "data-warehouse", "engine": "Redshift", "version": "1.0", "status": "stopped", "size": "dc2.large", "tenant_id": "org_initech"},
]

LOGS = [
    {"_id": "log-001", "action": "user.login", "user_id": "auth0|abc001", "resource": "/cloud", "level": "info", "tenant_id": "org_acme", "timestamp": "2026-06-01T08:00:00Z"},
    {"_id": "log-002", "action": "resource.create", "user_id": "auth0|abc001", "resource": "/cloud", "level": "info", "tenant_id": "org_acme", "timestamp": "2026-06-01T08:15:00Z"},
    {"_id": "log-003", "action": "user.login", "user_id": "auth0|abc002", "resource": "/database", "level": "info", "tenant_id": "org_globex", "timestamp": "2026-06-02T09:00:00Z"},
    {"_id": "log-004", "action": "access.denied", "user_id": "auth0|abc003", "resource": "/admin/users", "level": "warning", "tenant_id": "org_globex", "timestamp": "2026-06-02T09:05:00Z"},
    {"_id": "log-005", "action": "token.refresh", "user_id": "auth0|abc002", "resource": "/profile", "level": "info", "tenant_id": "org_initech", "timestamp": "2026-06-03T11:00:00Z"},
    {"_id": "log-006", "action": "user.logout", "user_id": "auth0|abc001", "resource": "/", "level": "info", "tenant_id": "org_acme", "timestamp": "2026-06-03T17:30:00Z"},
]

USERS = [
    {"_id": "usr-001", "email": "alice@acme.com", "auth0_id": "auth0|alice001", "role": "admin", "tenant_id": "org_acme", "groups": ["grp-001"], "status": "active"},
    {"_id": "usr-002", "email": "bob@acme.com", "auth0_id": "auth0|bob002", "role": "viewer", "tenant_id": "org_acme", "groups": ["grp-002"], "status": "active"},
    {"_id": "usr-003", "email": "charlie@globex.com", "auth0_id": "auth0|charlie003", "role": "editor", "tenant_id": "org_globex", "groups": ["grp-003"], "status": "active"},
    {"_id": "usr-004", "email": "diana@globex.com", "auth0_id": "auth0|diana004", "role": "viewer", "tenant_id": "org_globex", "groups": ["grp-002"], "status": "inactive"},
    {"_id": "usr-005", "email": "eve@initech.com", "auth0_id": "auth0|eve005", "role": "admin", "tenant_id": "org_initech", "groups": ["grp-001"], "status": "active"},
]

GROUPS = [
    {"_id": "grp-001", "name": "Admins", "permissions": ["admin:all", "read:cloud", "write:cloud", "read:database", "write:database", "read:reports"], "tenant_id": "org_acme"},
    {"_id": "grp-002", "name": "Viewers", "permissions": ["read:cloud", "read:database", "read:reports"], "tenant_id": "org_acme"},
    {"_id": "grp-003", "name": "Editors", "permissions": ["read:cloud", "write:cloud", "read:database", "write:database"], "tenant_id": "org_globex"},
]

ORGANIZATIONS = [
    {"_id": "org_acme", "name": "Acme Corp", "auth0_org_id": "org_acme", "plan": "enterprise", "domains": ["acme.com"], "status": "active"},
    {"_id": "org_globex", "name": "Globex Inc", "auth0_org_id": "org_globex", "plan": "pro", "domains": ["globex.com"], "status": "active"},
    {"_id": "org_initech", "name": "Initech LLC", "auth0_org_id": "org_initech", "plan": "starter", "domains": ["initech.com"], "status": "active"},
]


async def seed_database() -> None:
    db = get_db()

    collections = {
        "controls": CONTROLS,
        "db_instances": DB_INSTANCES,
        "logs": LOGS,
        "users": USERS,
        "groups": GROUPS,
        "organizations": ORGANIZATIONS,
    }

    for name, docs in collections.items():
        count = await db[name].count_documents({})
        if count == 0:
            await db[name].insert_many(docs)
            print(f"[seed] Inserted {len(docs)} documents into '{name}'")
        else:
            print(f"[seed] '{name}' already has {count} documents — skipping")
