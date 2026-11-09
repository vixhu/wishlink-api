import logging
from fastapi import APIRouter, Depends, HTTPException
from app.schemas.campaigns import CampaignListResponse
from app.schemas.users import UserResponse
from app.services.campaign_service import get_campaign_service
from app.services.user_service import get_user_service

router = APIRouter(tags=["Profiles"])

RESERVED_USERNAMES = frozenset(
    {
        "auth",
        "campaigns",
        "contributions",
        "docs",
        "health",
        "openapi.json",
        "payout-accounts",
        "payouts",
        "uploads",
        "users",
        "webhooks",
    }
)

def _reject_reserved_username(username: str):
    if username.strip().lower() in RESERVED_USERNAMES:
        raise HTTPException(status_code=404, detail="User not found")

@router.get("/{username}/campaigns", response_model=CampaignListResponse)
def get_user_campaigns(username: str, campaign_service=Depends(get_campaign_service)):
    try:
        _reject_reserved_username(username)
        return campaign_service.list_by_username(username)
    except HTTPException:
        raise
    except Exception:
        logging.exception("Get user campaigns failed")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/{username}", response_model=UserResponse)
def get_user_from_username(username: str, user_service=Depends(get_user_service)):
    try:
        _reject_reserved_username(username)
        return user_service.get_user_from_username(username)
    except HTTPException:
        raise
    except Exception:
        logging.exception("Get user request failed")
        raise HTTPException(status_code=500, detail="Internal server error")
