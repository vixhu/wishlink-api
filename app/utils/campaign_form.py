from datetime import datetime
from fastapi import HTTPException, UploadFile
from app.schemas.campaigns import CampaignCreate, CampaignUpdate
from app.services.media_service import MediaService

def _opt_str(form, key: str) -> str | None:
    if key not in form:
        return None
    value = form.get(key)
    if value is None:
        return None
    text = str(value).strip()
    return text or None

async def upload_cover_from_form(form, media_service: MediaService) -> str | None:
    file = form.get("cover_image")
    if not isinstance(file, UploadFile) or not file.filename:
        return None
    body = await file.read()
    return media_service.upload(
        "campaign_image",
        body,
        file.content_type or "",
        file.filename,
    )

def parse_create_form(form, uploaded_url: str | None) -> CampaignCreate:
    title = _opt_str(form, "title")
    if not title:
        raise HTTPException(status_code=422, detail="Title is required")
    if "goal_amount" not in form:
        raise HTTPException(status_code=422, detail="goal_amount is required")
    try:
        goal_amount = int(form.get("goal_amount"))
    except (TypeError, ValueError):
        raise HTTPException(status_code=422, detail="goal_amount must be an integer")
    deadline = None
    raw_deadline = _opt_str(form, "deadline")
    if raw_deadline:
        try:
            deadline = datetime.fromisoformat(raw_deadline.replace("Z", "+00:00"))
        except ValueError:
            raise HTTPException(status_code=422, detail="Invalid deadline")
    cover_image_url = uploaded_url if uploaded_url is not None else _opt_str(form, "cover_image_url")
    currency = _opt_str(form, "currency") or "INR"
    return CampaignCreate(
        title=title,
        description=_opt_str(form, "description"),
        goal_amount=goal_amount,
        currency=currency,
        product_url=_opt_str(form, "product_url"),
        cover_image_url=cover_image_url,
        deadline=deadline,
    )

def parse_update_form(form, uploaded_url: str | None) -> CampaignUpdate:
    kwargs: dict = {}
    if "title" in form:
        kwargs["title"] = str(form.get("title"))
    if "description" in form:
        kwargs["description"] = form.get("description")
    if "goal_amount" in form:
        try:
            kwargs["goal_amount"] = int(form.get("goal_amount"))
        except (TypeError, ValueError):
            raise HTTPException(status_code=422, detail="goal_amount must be an integer")
    if "currency" in form:
        kwargs["currency"] = str(form.get("currency"))
    if "product_url" in form:
        kwargs["product_url"] = form.get("product_url")
    if "status" in form:
        kwargs["status"] = str(form.get("status"))
    if "deadline" in form:
        raw = _opt_str(form, "deadline")
        if raw:
            try:
                kwargs["deadline"] = datetime.fromisoformat(raw.replace("Z", "+00:00"))
            except ValueError:
                raise HTTPException(status_code=422, detail="Invalid deadline")
        else:
            kwargs["deadline"] = None
    if uploaded_url:
        kwargs["cover_image_url"] = uploaded_url
    elif str(form.get("remove_cover", "")).lower() in ("1", "true", "yes"):
        kwargs["cover_image_url"] = ""
    elif "cover_image_url" in form:
        kwargs["cover_image_url"] = _opt_str(form, "cover_image_url")
    return CampaignUpdate(**kwargs)
