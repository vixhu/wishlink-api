from fastapi import FastAPI

from app.api.auth import router as auth_router
from app.api.users import router as users_router
from app.config import settings

app = FastAPI(
    title="Wishlink API",
    docs_url="/docs" if settings.docs_enabled else None,
    redoc_url=None,
    openapi_url="/openapi.json" if settings.docs_enabled else None,
)


app.include_router(auth_router)
app.include_router(users_router)

