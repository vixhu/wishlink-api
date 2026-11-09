import logging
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
