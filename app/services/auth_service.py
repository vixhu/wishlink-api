from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.services.password_service import PasswordService, get_password_service
from app.services.token_service import TokenService, get_token_service
from app.services.user_service import UserService, get_user_service
from app.services.validation_service import ValidationService, get_validation_service

class AuthService:
    def __init__(
        self,
        db,
        user_service: UserService,
        password_service: PasswordService,
        token_service: TokenService,
        validation_service: ValidationService,
    ):
        self.db = db
        self.user_service = user_service
        self.password_service = password_service
        self.token_service = token_service
        self.validation_service = validation_service

    def register_user(self, user_create):
        self.validation_service.validate_registration(user_create)
        self.user_service.check_if_email_exists(user_create.email)
        self.user_service.check_if_username_exists(user_create.username)

        user_create.password = self.password_service.hash_password(user_create.password)

        new_user = self.user_service.create_user(user_create)
        return {
            "message": "User created successfully",
            "user": self.user_service._serialize_user(new_user),
        }

    def login(self, email: str, password: str, ip_address: str | None = None, user_agent: str | None = None):
        user = self.user_service.find_user_by_email(email)
        if (
            not user
            or not user.is_active
            or not user.password_hash
            or not self.password_service.verify_password(password, user.password_hash)
        ):
            raise HTTPException(status_code=401, detail="Invalid email or password")

        access_token = self.token_service.create_access_token(user.id, bool(user.is_admin))
        return {
            "access_token": access_token,
            "token_type": "bearer",
            "expires_in": settings.access_token_expire_minutes * 60,
            "user": self.user_service._serialize_user(user),
            "is_admin": bool(user.is_admin),
        }


def get_auth_service(
    db: Session = Depends(get_db),
    user_service: UserService = Depends(get_user_service),
    password_service: PasswordService = Depends(get_password_service),
    token_service: TokenService = Depends(get_token_service),
    validation_service: ValidationService = Depends(get_validation_service),
) -> AuthService:
    return AuthService(db, user_service, password_service, token_service, validation_service)
