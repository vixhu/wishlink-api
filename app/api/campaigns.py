import logging
from fastapi import APIRouter, Depends, HTTPException
from app.schemas.campaigns import CampaignCreate, CampaignListResponse, CampaignResponse, CampaignResultResponse, CampaignUpdate
from app.schemas.users import MessageResponse
from app.services.campaign_service import get_campaign_service
from app.services.token_service import get_bearer_token

router = APIRouter(prefix="/campaigns", tags=["Campaigns"])
@router.get("/", response_model=CampaignListResponse)
def list_my_campaigns(
    token: str = Depends(get_bearer_token),
    campaign_service=Depends(get_campaign_service),
):
    try:
        return campaign_service.list_mine(token)
    except HTTPException:
        raise
    except Exception:
        logging.exception("List campaigns request failed")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/{slug}", response_model=CampaignResponse)
def get_campaign_by_slug(
    slug: str,
    campaign_service=Depends(get_campaign_service),
):
    try:
        return campaign_service.get_by_slug(slug)
    except HTTPException:
        raise
    except Exception:
        logging.exception("Get campaign by slug request failed")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.post("/", response_model=CampaignResultResponse)
def create_campaign(
    data: CampaignCreate,
    token: str = Depends(get_bearer_token),
    campaign_service=Depends(get_campaign_service),
):
    try:
        return campaign_service.create(token, data)
    except HTTPException:
        raise
    except Exception:
        logging.exception("Create campaign request failed")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.put("/{campaign_id}", response_model=CampaignResultResponse)
def update_campaign(
    campaign_id: int,
    data: CampaignUpdate,
    token: str = Depends(get_bearer_token),
    campaign_service=Depends(get_campaign_service),
):
    try:
        return campaign_service.update(token, campaign_id, data)
    except HTTPException:
        raise
    except Exception:
        logging.exception("Update campaign request failed")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.delete("/{campaign_id}", response_model=MessageResponse)
def delete_campaign(
    campaign_id: int,
    token: str = Depends(get_bearer_token),
    campaign_service=Depends(get_campaign_service),
):
    try:
        return campaign_service.delete(token, campaign_id)
    except HTTPException:
        raise
    except Exception:
        logging.exception("Delete campaign request failed")
        raise HTTPException(status_code=500, detail="Internal server error")
