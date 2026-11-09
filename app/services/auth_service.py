import logging
from fastapi import Depends, HTTPException
from app.config import settings
from app.services.token_service import get_token_service
from app.services.user_service import get_user_service, password_hasher
from app.services.user_session_service import get_user_session_service
from app.services.validation_service import get_validation_service
from app.utils.text import strip_and_lower

class AuthService:
    def __init__(self, user_service, token_service, validation_service, session_service):
        self.user_service = user_service
        self.token_service = token_service
        self.validation_service = validation_service
        self.session_service = session_service

    def _token_bundle(self, user):
        access = self.token_service.create_access_token(user.id, bool(user.is_admin))
        refresh = self.token_service.create_refresh_token(user.id, bool(user.is_admin))
        self.session_service.create_session(user.id, refresh)
        return {
            "access_token": access,
            "refresh_token": refresh,
            "token_type": "bearer",
            "expires_in": settings.access_token_expire_minutes * 60,
            "refresh_expires_in": settings.refresh_token_expire_days * 86400,
            "user": self.user_service._serialize_user(user),
            "is_admin": bool(user.is_admin),
        }

    def register_user(self, user_create):
        try:
            self.validation_service.validate_registration(user_create)
            self.user_service.check_if_email_exists(user_create.email)
            self.user_service.check_if_username_exists(user_create.username)
            new_user = self.user_service.create_user(user_create)
            return {
                "message": "User created successfully",
                "user": self.user_service._serialize_user(new_user),
            }
        except HTTPException:
            raise
        except Exception:
            logging.exception("Register user failed")
            raise HTTPException(status_code=500, detail="Internal server error")

    def login(self, email: str, password: str):
        try:
            user = self.user_service.find_user_by_email(strip_and_lower(email))
            password_matches = False
            if user and user.password_hash:
                try:
                    password_matches = password_hasher.verify(password, user.password_hash)
                except Exception:
                    password_matches = False
            if not user or not user.is_active or not password_matches:
                raise HTTPException(status_code=401, detail="Invalid email or password")
            return self._token_bundle(user)
        except HTTPException:
            raise
        except Exception:
            logging.exception("Login failed")
            raise HTTPException(status_code=500, detail="Internal server error")

    def refresh(self, refresh_token: str):
        user_id = self.session_service.refresh(refresh_token)
        user = self.user_service.get_user_by_id(user_id)
        if not user or not user.is_active:
            raise HTTPException(status_code=401, detail="Invalid refresh token")
        access = self.token_service.create_access_token(user.id, bool(user.is_admin))
        return {
            "access_token": access,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "expires_in": settings.access_token_expire_minutes * 60,
            "refresh_expires_in": settings.refresh_token_expire_days * 86400,
            "user": self.user_service._serialize_user(user),
            "is_admin": bool(user.is_admin),
        }

    def logout(self, refresh_token: str):
        self.session_service.revoke(refresh_token)
        return {"message": "Logged out successfully"}

    def forgot_password(self, email: str):
        user = self.user_service.find_user_by_email(strip_and_lower(email))
        if not user:
            return {"message": "If that email exists, a reset link was sent", "reset_token": None}
        token = self.token_service.create_password_reset_token(user.id)
        resp = {"message": "If that email exists, a reset link was sent", "reset_token": None}
        if settings.payment_dev_mode:
            resp["reset_token"] = token
        return resp

    def reset_password(self, token: str, new_password: str):
        self.validation_service.check_password_validity(new_password)
        user_id = self.token_service.verify_temp_purpose_token(token, "password_reset")
        self.user_service.set_password(user_id, new_password)
        return {"message": "Password reset successfully"}

    def change_password(self, token: str, current_password: str, new_password: str):
        user = self.user_service.get_user_from_token(token)
        if not password_hasher.verify(current_password, user.password_hash):
            raise HTTPException(status_code=401, detail="Current password is incorrect")
        self.validation_service.check_password_validity(new_password)
        self.user_service.set_password(user.id, new_password)
        return {"message": "Password changed successfully"}

    def request_email_verification(self, token: str):
        user = self.user_service.get_user_from_token(token)
        if user.is_verified:
            return {"message": "Email already verified", "verification_token": None}
        verify_token = self.token_service.create_email_verify_token(user.id)
        resp = {"message": "Verification token issued", "verification_token": None}
        if settings.payment_dev_mode:
            resp["verification_token"] = verify_token
        return resp

    def confirm_email_verification(self, verify_token: str):
        user_id = self.token_service.verify_temp_purpose_token(verify_token, "email_verify")
        self.user_service.mark_email_verified(user_id)
        return {"message": "Email verified successfully"}

def get_auth_service(
    user_service=Depends(get_user_service),
    token_service=Depends(get_token_service),
    validation_service=Depends(get_validation_service),
    session_service=Depends(get_user_session_service),
):
    return AuthService(user_service, token_service, validation_service, session_service)
