import logging
from fastapi import APIRouter, Depends, HTTPException
from app.schemas.auth import ChangePasswordRequest, ForgotPasswordRequest, ForgotPasswordResponse, LogoutRequest, RefreshRequest, ResetPasswordRequest, TokenResponse, VerifyEmailConfirmRequest, VerifyEmailRequestResponse
from app.schemas.users import LoginResponse, MessageResponse, UserCreate, UserLogin
from app.services.auth_service import get_auth_service
from app.services.token_service import get_bearer_token

router = APIRouter(prefix="/auth", tags=["Authentication"])

# post

@router.post("/login", response_model=LoginResponse)
def login(credentials: UserLogin, auth_service=Depends(get_auth_service)):
    try:
        return auth_service.login(credentials.email, credentials.password)
    except HTTPException:
        raise
    except Exception:
        logging.exception("Login request failed")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.post("/register", response_model=MessageResponse)
def register(user_data: UserCreate, auth_service=Depends(get_auth_service)):
    try:
        result = auth_service.register_user(user_data)
        return {"message": result["message"]}
    except HTTPException:
        raise
    except Exception:
        logging.exception("Register request failed")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.post("/refresh", response_model=TokenResponse)
def refresh(data: RefreshRequest, auth_service=Depends(get_auth_service)):
    try:
        return auth_service.refresh(data.refresh_token)
    except HTTPException:
        raise
    except Exception:
        logging.exception("Refresh request failed")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.post("/logout", response_model=MessageResponse)
def logout(data: LogoutRequest, auth_service=Depends(get_auth_service)):
    try:
        return auth_service.logout(data.refresh_token)
    except HTTPException:
        raise
    except Exception:
        logging.exception("Logout request failed")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.post("/forgot-password", response_model=ForgotPasswordResponse)
def forgot_password(data: ForgotPasswordRequest, auth_service=Depends(get_auth_service)):
    try:
        return auth_service.forgot_password(data.email)
    except HTTPException:
        raise
    except Exception:
        logging.exception("Forgot password request failed")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.post("/reset-password", response_model=MessageResponse)
def reset_password(data: ResetPasswordRequest, auth_service=Depends(get_auth_service)):
    try:
        return auth_service.reset_password(data.token, data.new_password)
    except HTTPException:
        raise
    except Exception:
        logging.exception("Reset password request failed")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.post("/change-password", response_model=MessageResponse)
def change_password(
    data: ChangePasswordRequest,
    token: str = Depends(get_bearer_token),
    auth_service=Depends(get_auth_service),
):
    try:
        return auth_service.change_password(token, data.current_password, data.new_password)
    except HTTPException:
        raise
    except Exception:
        logging.exception("Change password request failed")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.post("/verify-email/request", response_model=VerifyEmailRequestResponse)
def request_verify_email(token: str = Depends(get_bearer_token), auth_service=Depends(get_auth_service)):
    try:
        return auth_service.request_email_verification(token)
    except HTTPException:
        raise
    except Exception:
        logging.exception("Request verify email failed")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.post("/verify-email/confirm", response_model=MessageResponse)
def confirm_verify_email(data: VerifyEmailConfirmRequest, auth_service=Depends(get_auth_service)):
    try:
        return auth_service.confirm_email_verification(data.token)
    except HTTPException:
        raise
    except Exception:
        logging.exception("Confirm verify email failed")
        raise HTTPException(status_code=500, detail="Internal server error")
