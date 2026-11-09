from fastapi import FastAPI

from app.config import settings

app = FastAPI(
    title="Wishlink API",
    docs_url="/" if settings.docs_enabled else None,
    redoc_url=None,
    openapi_url="/openapi.json" if settings.docs_enabled else None,
)


@app.get("/health")
def health():
    return {"status": "ok"}
