import logging

from fastapi import APIRouter, Depends, HTTPException

from app.schemas.users import LoginResponse, UserLogin
from app.services.auth_service import AuthService, get_auth_service

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/login", response_model=LoginResponse)
def login(
    credentials: UserLogin,
    auth_service: AuthService = Depends(get_auth_service),
):
    try:
        return auth_service.login(credentials.email, credentials.password)
    except HTTPException:
        raise
    except Exception:
        logging.exception("Login request failed")
        raise HTTPException(status_code=500, detail="Internal server error")
