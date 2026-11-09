import logging
import os
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles

from app.api import auth, campaigns, contributions, payment_events, payout_accounts, payouts, profiles, users
from app.config import settings

app = FastAPI(
    title="WishLink API",
    description="Backend API for WishLink",
    version="1.0.0",
    docs_url="/" if settings.docs_enabled else None,
    redoc_url=None,
    openapi_url="/openapi.json" if settings.docs_enabled else None,
)

if settings.docs_enabled:

    @app.get("/docs", include_in_schema=False)
    def redirect_legacy_docs():
        return RedirectResponse(url="/", status_code=307)

origins = [
    "http://localhost:3000",
    "http://localhost:5173",
]

if settings.cors_origins:
    origins.extend(origin.strip() for origin in settings.cors_origins.split(",") if origin.strip())

app.add_middleware(
    CORSMiddleware,
    allow_origins=list(set(origins)),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logging.exception("Unhandled server error")
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})

# get

@app.get("/health", tags=["Health"])
def health():
    from sqlalchemy import text
    from app.database import SessionLocal
    try:
        db = SessionLocal()
        db.execute(text("SELECT 1"))
        db.close()
        return {"status": "ok", "database": "ok"}
    except Exception:
        logging.exception("Health check failed")
        return JSONResponse(status_code=503, content={"status": "degraded", "database": "error"})

app.include_router(auth.router)
app.include_router(campaigns.router)
app.include_router(contributions.router)
app.include_router(payment_events.router)
app.include_router(payout_accounts.router)
app.include_router(payouts.router)
app.include_router(users.router)
app.include_router(profiles.router)

if not os.environ.get("VERCEL"):
    uploads_dir = Path("uploads")
    uploads_dir.mkdir(exist_ok=True)
    app.mount("/uploads", StaticFiles(directory=str(uploads_dir)), name="uploads")
