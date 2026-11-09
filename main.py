import logging
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.config import settings
from app.api import auth
from app.api import campaign_images
from app.api import campaigns
from app.api import contributions
from app.api import payment_events
from app.api import payout_accounts
from app.api import payouts
from app.api import users


app = FastAPI(
    title="WishLink API",
    description="Backend API for WishLink",
    version="1.0.0",
    docs_url="/docs" if settings.docs_enabled else None,
    redoc_url=None,
    openapi_url="/openapi.json" if settings.docs_enabled else None,
)

origins = [
    "http://localhost:3000",
    "http://localhost:5173",
]

extra_origins = getattr(settings, "cors_origins", None)
if extra_origins:
    origins.extend(origin.strip() for origin in extra_origins.split(",") if origin.strip())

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


@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok"}


app.include_router(auth.router)
app.include_router(users.router)
app.include_router(campaigns.router)
app.include_router(campaign_images.router)
app.include_router(contributions.router)
app.include_router(payout_accounts.router)
app.include_router(payouts.router)
app.include_router(payment_events.router)
