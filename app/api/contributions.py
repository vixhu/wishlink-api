import logging
from fastapi import APIRouter, Depends, HTTPException
from app.schemas.contributions import ContributionCreate, ContributionListResponse, ContributionResponse, ContributionResultResponse
from app.services.contribution_service import get_contribution_service
from app.services.token_service import get_optional_bearer_token

router = APIRouter(prefix="/contributions", tags=["Contributions"])
@router.post("/", response_model=ContributionResultResponse)
def create_contribution(
    data: ContributionCreate,
    token: str | None = Depends(get_optional_bearer_token),
    service=Depends(get_contribution_service),
):
    try:
        return service.create(data, token)
    except HTTPException:
        raise
    except Exception:
        logging.exception("Create contribution request failed")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/campaign/{campaign_id}", response_model=ContributionListResponse)
def list_contributions_for_campaign(
    campaign_id: int,
    token: str | None = Depends(get_optional_bearer_token),
    service=Depends(get_contribution_service),
):
    try:
        return service.list_by_campaign(campaign_id, token)
    except HTTPException:
        raise
    except Exception:
        logging.exception("List contributions request failed")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/{contribution_id}", response_model=ContributionResponse)
def get_contribution(
    contribution_id: int,
    token: str | None = Depends(get_optional_bearer_token),
    service=Depends(get_contribution_service),
):
    try:
        return service.get_by_id(contribution_id, token)
    except HTTPException:
        raise
    except Exception:
        logging.exception("Get contribution request failed")
        raise HTTPException(status_code=500, detail="Internal server error")
