import logging
import sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent
if str(root) not in sys.path:
    sys.path.insert(0, str(root))


def _startup_error_app(exc: BaseException):
    from fastapi import FastAPI
    from fastapi.responses import JSONResponse

    missing = []
    errors = getattr(exc, "errors", None)
    if callable(errors):
        for item in errors():
            loc = item.get("loc") or ()
            if loc:
                missing.append(str(loc[-1]))

    if missing:
        detail = "Missing environment variables: " + ", ".join(missing)
    else:
        detail = "The API process failed while starting. Check the Vercel function logs."

    logging.exception("WishLink API failed to start", exc_info=exc)
    fallback = FastAPI(title="WishLink API", docs_url=None, redoc_url=None, openapi_url=None)

    @fallback.api_route(
        "/{full_path:path}",
        methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS", "HEAD"],
    )
    async def startup_failed(full_path: str = ""):
        return JSONResponse(status_code=500, content={"detail": detail})

    return fallback


def _load_app():
    try:
        from main import app as fastapi_app
        return fastapi_app
    except Exception as exc:
        return _startup_error_app(exc)


app = _load_app()
