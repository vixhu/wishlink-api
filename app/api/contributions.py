import logging
from fastapi import APIRouter, Depends, HTTPException
from app.schemas.contributions import CheckoutResponse, ContributionCreate, ContributionListResponse, ContributionResponse, ContributionResultResponse, DevPaymentConfirm
from app.services.contribution_service import get_contribution_service
from app.services.payment_service import get_payment_service
from app.services.token_service import get_bearer_token, get_optional_bearer_token

router = APIRouter(prefix="/contributions", tags=["Contributions"])

# get

@router.get("/me", response_model=ContributionListResponse)
def list_my_contributions(
    token: str = Depends(get_bearer_token),
    service=Depends(get_contribution_service),
):
    try:
        return service.list_mine(token)
    except HTTPException:
        raise
    except Exception:
        logging.exception("List my contributions failed")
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

# post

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

@router.post("/{contribution_id}/checkout", response_model=CheckoutResponse)
def checkout_contribution(contribution_id: int, payment_service=Depends(get_payment_service)):
    try:
        return payment_service.create_checkout(contribution_id)
    except HTTPException:
        raise
    except Exception:
        logging.exception("Checkout contribution failed")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.post("/{contribution_id}/dev-confirm", response_model=ContributionResultResponse)
def dev_confirm_contribution(
    contribution_id: int,
    data: DevPaymentConfirm,
    payment_service=Depends(get_payment_service),
    contribution_service=Depends(get_contribution_service),
):
    try:
        payment_service.dev_confirm_payment(contribution_id, data.gateway_payment_id)
        return {
            "message": "Payment confirmed",
            "contribution": contribution_service.get_by_id(contribution_id, None),
        }
    except HTTPException:
        raise
    except Exception:
        logging.exception("Dev confirm contribution failed")
        raise HTTPException(status_code=500, detail="Internal server error")
