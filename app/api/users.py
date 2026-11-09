import logging
from fastapi import APIRouter, Depends, HTTPException
from app.schemas.users import MessageResponse, UserCreate, UserResultResponse, UserResponse, UserUpdate
from app.services.auth_service import AuthService, get_auth_service
from app.services.token_service import get_bearer_token
from app.services.user_service import UserService, get_user_service

router = APIRouter(prefix="/users", tags=["Users"])


@router.post("/", response_model=UserResultResponse)
def create_user(
    user_data: UserCreate,
    auth_service: AuthService = Depends(get_auth_service),
):
    try:
        return auth_service.register_user(user_data)
    except HTTPException:
        raise
    except Exception:
        logging.exception("Create user request failed")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/user", response_model=UserResponse)
def get_user(
    token: str = Depends(get_bearer_token),
    user_service: UserService = Depends(get_user_service),
):
    try:
        return user_service.get_user(token)
    except HTTPException:
        raise
    except Exception:
        logging.exception("Get user request failed")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/{username}", response_model=UserResponse)
def get_user_from_username(
    username: str,
    user_service: UserService = Depends(get_user_service),
):
    try:
        return user_service.get_user_from_username(username)
    except HTTPException:
        raise
    except Exception:
        logging.exception("Get user request failed")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.put("/user", response_model=UserResultResponse)
def update_user(
    user_data: UserUpdate,
    token: str = Depends(get_bearer_token),
    user_service: UserService = Depends(get_user_service),
):
    try:
        return user_service.update_user(token, user_data)
    except HTTPException:
        raise
    except Exception:
        logging.exception("Update user request failed")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.delete("/user", response_model=MessageResponse)
def delete_user(
    token: str = Depends(get_bearer_token),
    user_service: UserService = Depends(get_user_service),
):
    try:
        return user_service.delete_user(token)
    except HTTPException:
        raise
    except Exception:
        logging.exception("Delete user request failed")
        raise HTTPException(status_code=500, detail="Internal server error")
