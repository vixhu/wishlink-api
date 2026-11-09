import logging
from fastapi import APIRouter, Depends, HTTPException
from app.schemas.payout_accounts import PayoutAccountCreate, PayoutAccountLinkRequest, PayoutAccountLinkResponse, PayoutAccountListResponse, PayoutAccountResultResponse, PayoutAccountUpdate
from app.schemas.users import MessageResponse
from app.services.payout_account_service import get_payout_account_service
from app.services.token_service import get_bearer_token

router = APIRouter(prefix="/payout-accounts", tags=["Payout Accounts"])

# get

@router.get("/", response_model=PayoutAccountListResponse)
def list_payout_accounts(
    token: str = Depends(get_bearer_token),
    service=Depends(get_payout_account_service),
):
    try:
        return service.list_mine(token)
    except HTTPException:
        raise
    except Exception:
        logging.exception("List payout accounts request failed")
        raise HTTPException(status_code=500, detail="Internal server error")

# post

@router.post("/", response_model=PayoutAccountResultResponse)
def create_payout_account(
    data: PayoutAccountCreate,
    token: str = Depends(get_bearer_token),
    service=Depends(get_payout_account_service),
):
    try:
        return service.create(token, data)
    except HTTPException:
        raise
    except Exception:
        logging.exception("Create payout account request failed")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.post("/link", response_model=PayoutAccountLinkResponse)
def link_payout_account(
    data: PayoutAccountLinkRequest,
    token: str = Depends(get_bearer_token),
    service=Depends(get_payout_account_service),
):
    try:
        return service.link_gateway_account(token, data)
    except HTTPException:
        raise
    except Exception:
        logging.exception("Link payout account failed")
        raise HTTPException(status_code=500, detail="Internal server error")

# put

@router.put("/{account_id}", response_model=PayoutAccountResultResponse)
def update_payout_account(
    account_id: int,
    data: PayoutAccountUpdate,
    token: str = Depends(get_bearer_token),
    service=Depends(get_payout_account_service),
):
    try:
        return service.update(token, account_id, data)
    except HTTPException:
        raise
    except Exception:
        logging.exception("Update payout account request failed")
        raise HTTPException(status_code=500, detail="Internal server error")

# delete

@router.delete("/{account_id}", response_model=MessageResponse)
def delete_payout_account(
    account_id: int,
    token: str = Depends(get_bearer_token),
    service=Depends(get_payout_account_service),
):
    try:
        return service.delete(token, account_id)
    except HTTPException:
        raise
    except Exception:
        logging.exception("Delete payout account request failed")
        raise HTTPException(status_code=500, detail="Internal server error")
