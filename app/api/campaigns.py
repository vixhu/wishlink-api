import logging
from fastapi import APIRouter, Depends, HTTPException, Query
from app.schemas.campaigns import CampaignCreate, CampaignListResponse, CampaignResponse, CampaignResultResponse, CampaignUpdate
from app.schemas.contributions import ContributionListResponse
from app.schemas.users import MessageResponse
from app.services.campaign_service import get_campaign_service
from app.services.contribution_service import get_contribution_service
from app.services.token_service import get_bearer_token, get_optional_bearer_token

router = APIRouter(prefix="/campaigns", tags=["Campaigns"])

# get

@router.get("/", response_model=CampaignListResponse)
def list_my_campaigns(token: str = Depends(get_bearer_token), campaign_service=Depends(get_campaign_service)):
    try:
        return campaign_service.list_mine(token)
    except HTTPException:
        raise
    except Exception:
        logging.exception("List campaigns request failed")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/public", response_model=CampaignListResponse)
def list_public_campaigns(
    limit: int = Query(50, ge=1, le=100),
    campaign_service=Depends(get_campaign_service),
):
    try:
        return campaign_service.list_public(limit)
    except HTTPException:
        raise
    except Exception:
        logging.exception("List public campaigns failed")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/id/{campaign_id}", response_model=CampaignResponse)
def get_campaign_by_id(
    campaign_id: int,
    token: str = Depends(get_bearer_token),
    campaign_service=Depends(get_campaign_service),
):
    try:
        return campaign_service.get_by_id(token, campaign_id)
    except HTTPException:
        raise
    except Exception:
        logging.exception("Get campaign by id failed")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/{campaign_id:int}/contributions", response_model=ContributionListResponse)
def list_campaign_contributions_owner(
    campaign_id: int,
    token: str = Depends(get_bearer_token),
    contribution_service=Depends(get_contribution_service),
):
    try:
        return contribution_service.list_for_owner_campaign(token, campaign_id)
    except HTTPException:
        raise
    except Exception:
        logging.exception("List owner campaign contributions failed")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/{slug}", response_model=CampaignResponse)
def get_campaign_by_slug(
    slug: str,
    token: str | None = Depends(get_optional_bearer_token),
    campaign_service=Depends(get_campaign_service),
):
    try:
        return campaign_service.get_by_slug(slug, token)
    except HTTPException:
        raise
    except Exception:
        logging.exception("Get campaign by slug request failed")
        raise HTTPException(status_code=500, detail="Internal server error")

# post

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

# put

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

# delete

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
