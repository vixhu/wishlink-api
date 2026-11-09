import logging
from fastapi import APIRouter, Depends, HTTPException
from app.schemas.payouts import PayoutCreate, PayoutListResponse, PayoutResultResponse
from app.services.payout_service import get_payout_service
from app.services.token_service import get_bearer_token

router = APIRouter(prefix="/payouts", tags=["Payouts"])

@router.post("/", response_model=PayoutResultResponse)
def create_payout(
    data: PayoutCreate,
    token: str = Depends(get_bearer_token),
    service=Depends(get_payout_service),
):
    try:
        return service.create(token, data)
    except HTTPException:
        raise
    except Exception:
        logging.exception("Create payout request failed")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/campaign/{campaign_id}", response_model=PayoutListResponse)
def list_payouts_for_campaign(
    campaign_id: int,
    token: str = Depends(get_bearer_token),
    service=Depends(get_payout_service),
):
    try:
        return service.list_by_campaign(token, campaign_id)
    except HTTPException:
        raise
    except Exception:
        logging.exception("List payouts request failed")
        raise HTTPException(status_code=500, detail="Internal server error")
