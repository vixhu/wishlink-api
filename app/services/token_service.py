import hashlib
import logging
import secrets
from datetime import datetime, timedelta, timezone
from typing import Annotated
from fastapi import Depends, Header, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import ExpiredSignatureError, InvalidTokenError, decode as jwt_decode, encode as jwt_encode
from app.config import settings

oauth2_scheme = HTTPBearer(auto_error=True)
optional_bearer = HTTPBearer(auto_error=False)

def get_bearer_token(credentials: HTTPAuthorizationCredentials = Depends(oauth2_scheme)) -> str:
    return credentials.credentials

def get_optional_bearer_token(
    credentials: HTTPAuthorizationCredentials | None = Depends(optional_bearer),
) -> str | None:
    if credentials is None:
        return None
    return credentials.credentials

class TokenService:
    @staticmethod
    def verify_access_token(token: str):
        try:
            payload = jwt_decode(token, settings.access_secret, algorithms=[settings.algorithm])
            return payload["sub"]
        except ExpiredSignatureError:
            raise HTTPException(status_code=401, detail="Token has expired")
        except InvalidTokenError:
            raise HTTPException(status_code=401, detail="Invalid Token")

    def create_access_token(self, user_id: int, is_admin: bool):
        return self.create_jwt_token(
            data={"sub": str(user_id), "is_admin": is_admin},
            secret=settings.access_secret,
            expires_delta=timedelta(minutes=settings.access_token_expire_minutes),
        )

    def create_refresh_token(self, user_id: int, is_admin: bool) -> str:
        refresh_secret = settings.refresh_secret or settings.access_secret
        return self.create_jwt_token(
            data={"sub": str(user_id), "is_admin": is_admin, "typ": "refresh"},
            secret=refresh_secret,
            expires_delta=timedelta(days=settings.refresh_token_expire_days),
        )

    @staticmethod
    def verify_refresh_token(token: str) -> str:
        refresh_secret = settings.refresh_secret or settings.access_secret
        try:
            payload = jwt_decode(token, refresh_secret, algorithms=[settings.algorithm])
            if payload.get("typ") != "refresh":
                raise HTTPException(status_code=401, detail="Invalid refresh token")
            return payload["sub"]
        except ExpiredSignatureError:
            raise HTTPException(status_code=401, detail="Refresh token has expired")
        except InvalidTokenError:
            raise HTTPException(status_code=401, detail="Invalid refresh token")

    def create_email_verify_token(self, user_id: int) -> str:
        temp_secret = settings.temp_secret or settings.access_secret
        return self.create_jwt_token(
            data={"sub": str(user_id), "purpose": "email_verify"},
            secret=temp_secret,
            expires_delta=timedelta(minutes=settings.email_verify_expire_minutes),
        )

    def create_password_reset_token(self, user_id: int) -> str:
        temp_secret = settings.temp_secret or settings.access_secret
        return self.create_jwt_token(
            data={"sub": str(user_id), "purpose": "password_reset"},
            secret=temp_secret,
            expires_delta=timedelta(minutes=settings.reset_token_expire_minutes),
        )

    @staticmethod
    def verify_temp_purpose_token(token: str, purpose: str) -> int:
        temp_secret = settings.temp_secret or settings.access_secret
        try:
            payload = jwt_decode(token, temp_secret, algorithms=[settings.algorithm])
            if payload.get("purpose") != purpose:
                raise HTTPException(status_code=401, detail="Invalid token")
            return int(payload["sub"])
        except ExpiredSignatureError:
            raise HTTPException(status_code=401, detail="Token has expired")
        except (InvalidTokenError, TypeError, ValueError):
            raise HTTPException(status_code=401, detail="Invalid token")

    @staticmethod
    def new_opaque_token() -> str:
        return secrets.token_urlsafe(32)

    @staticmethod
    def hash_token(token: str) -> str:
        return hashlib.sha256(token.encode("utf-8")).hexdigest()

    @staticmethod
    def create_jwt_token(data: dict, secret: str, expires_delta: timedelta):
        to_encode = data.copy()
        expire = datetime.now(timezone.utc) + expires_delta
        to_encode.update({"exp": expire, "iat": datetime.now(timezone.utc)})
        return jwt_encode(to_encode, secret, algorithm=settings.algorithm)

def get_token_service():
    return TokenService()

def verify_webhook_secret(
    x_webhook_secret: Annotated[str | None, Header()] = None,
) -> None:
    expected = settings.webhook_secret
    if not expected:
        logging.warning("webhook_secret is not configured")
        raise HTTPException(status_code=503, detail="Webhook not configured")
    if not x_webhook_secret or x_webhook_secret != expected:
        raise HTTPException(status_code=401, detail="Invalid webhook secret")
