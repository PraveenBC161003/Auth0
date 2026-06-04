from __future__ import annotations

from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.auth.errors import AuthError
from app.db.connection import connect_db, close_db
from app.db.seed import seed_database
from app.routes import public, profile, cloud, database, reports, admin, accounts, workload, m2m_demo

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    await connect_db()
    await seed_database()
    yield
    await close_db()


app = FastAPI(
    title="Auth0 FastAPI SaaS POC",
    description=(
        "Proof of concept demonstrating Auth0 authentication, "
        "authorization, RBAC, multi-tenancy, MFA, Enterprise SSO, and M2M "
        "using FastAPI."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# ---------------------------------------------------------------------------
# CORS
# ---------------------------------------------------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# Global exception handler for AuthError
# ---------------------------------------------------------------------------
@app.exception_handler(AuthError)
async def auth_error_handler(request: Request, exc: AuthError):
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": "authorization_error", "message": exc.detail},
    )

# ---------------------------------------------------------------------------
# Routers
# ---------------------------------------------------------------------------
app.include_router(public.router)
app.include_router(profile.router)
app.include_router(cloud.router)
app.include_router(database.router)
app.include_router(reports.router)
app.include_router(admin.router)
app.include_router(accounts.router)
app.include_router(workload.router)
app.include_router(m2m_demo.router)


@app.get("/", tags=["Root"])
async def root():
    return {
        "service": "Auth0 FastAPI SaaS POC",
        "version": "1.0.0",
        "docs": "/docs",
        "tenant": settings.auth0_domain,
    }
