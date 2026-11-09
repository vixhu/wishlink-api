import logging
from fastapi import APIRouter, Depends, HTTPException
from app.schemas.campaigns import CampaignListResponse
from app.schemas.contributions import ContributionListResponse
from app.schemas.users import MessageResponse, UserCreate, UserResultResponse, UserResponse, UserUpdate
from app.services.auth_service import get_auth_service
from app.services.campaign_service import get_campaign_service
from app.services.contribution_service import get_contribution_service
from app.services.token_service import get_bearer_token
from app.services.user_service import get_user_service

router = APIRouter(prefix="/users", tags=["Users"])

@router.get("/", response_model=UserResponse)
def get_user(token: str = Depends(get_bearer_token), user_service=Depends(get_user_service)):
    try:
        return user_service.get_user(token)
    except HTTPException:
        raise
    except Exception:
        logging.exception("Get user request failed")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.post("/", response_model=UserResultResponse)
def create_user(user_data: UserCreate, auth_service=Depends(get_auth_service)):
    try:
        return auth_service.register_user(user_data)
    except HTTPException:
        raise
    except Exception:
        logging.exception("Create user request failed")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.put("/", response_model=UserResultResponse)
def update_user(
    user_data: UserUpdate,
    token: str = Depends(get_bearer_token),
    user_service=Depends(get_user_service),
):
    try:
        return user_service.update_user(token, user_data)
    except HTTPException:
        raise
    except Exception:
        logging.exception("Update user request failed")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.delete("/", response_model=MessageResponse)
def delete_user(token: str = Depends(get_bearer_token), user_service=Depends(get_user_service)):
    try:
        return user_service.delete_user(token)
    except HTTPException:
        raise
    except Exception:
        logging.exception("Delete user request failed")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/me/contributions", response_model=ContributionListResponse)
def get_my_contributions(
    token: str = Depends(get_bearer_token),
    contribution_service=Depends(get_contribution_service),
):
    try:
        return contribution_service.list_mine(token)
    except HTTPException:
        raise
    except Exception:
        logging.exception("Get my contributions failed")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/{username}/campaigns", response_model=CampaignListResponse)
def get_user_campaigns(username: str, campaign_service=Depends(get_campaign_service)):
    try:
        return campaign_service.list_by_username(username)
    except HTTPException:
        raise
    except Exception:
        logging.exception("Get user campaigns failed")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/{username}", response_model=UserResponse)
def get_user_from_username(username: str, user_service=Depends(get_user_service)):
    try:
        return user_service.get_user_from_username(username)
    except HTTPException:
        raise
    except Exception:
        logging.exception("Get user request failed")
        raise HTTPException(status_code=500, detail="Internal server error")
