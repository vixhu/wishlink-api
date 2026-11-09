import logging
from fastapi import APIRouter, Depends, HTTPException
from app.schemas.campaign_images import CampaignImageCreate, CampaignImageListResponse, CampaignImageResultResponse, CampaignImageUpdate
from app.schemas.users import MessageResponse
from app.services.campaign_image_service import get_campaign_image_service
from app.services.token_service import get_bearer_token

router = APIRouter(prefix="/campaigns/{campaign_id}/images", tags=["Campaign Images"])
@router.get("/", response_model=CampaignImageListResponse)
def list_campaign_images(
    campaign_id: int,
    service=Depends(get_campaign_image_service),
):
    try:
        return service.list_for_campaign(campaign_id)
    except HTTPException:
        raise
    except Exception:
        logging.exception("List campaign images request failed")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.post("/", response_model=CampaignImageResultResponse)
def create_campaign_image(
    campaign_id: int,
    data: CampaignImageCreate,
    token: str = Depends(get_bearer_token),
    service=Depends(get_campaign_image_service),
):
    try:
        return service.create(token, campaign_id, data)
    except HTTPException:
        raise
    except Exception:
        logging.exception("Create campaign image request failed")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.put("/{image_id}", response_model=CampaignImageResultResponse)
def update_campaign_image(
    campaign_id: int,
    image_id: int,
    data: CampaignImageUpdate,
    token: str = Depends(get_bearer_token),
    service=Depends(get_campaign_image_service),
):
    try:
        return service.update(token, campaign_id, image_id, data)
    except HTTPException:
        raise
    except Exception:
        logging.exception("Update campaign image request failed")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.delete("/{image_id}", response_model=MessageResponse)
def delete_campaign_image(
    campaign_id: int,
    image_id: int,
    token: str = Depends(get_bearer_token),
    service=Depends(get_campaign_image_service),
):
    try:
        return service.delete(token, campaign_id, image_id)
    except HTTPException:
        raise
    except Exception:
        logging.exception("Delete campaign image request failed")
        raise HTTPException(status_code=500, detail="Internal server error")
