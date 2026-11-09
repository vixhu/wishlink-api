import hashlib
import logging
from datetime import timedelta
from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session
from app.config import settings
from app.database import get_db
from app.models.user_sessions import UserSession
from app.services.token_service import TokenService, get_token_service
from app.utils.datetime_utils import get_utc_now

class UserSessionService:
    def __init__(self, db: Session, token_service: TokenService):
        self.db = db
        self.token_service = token_service

    def create_session(self, user_id: int, refresh_token: str):
        try:
            expires_at = get_utc_now() + timedelta(days=settings.refresh_token_expire_days)
            session = UserSession(
                user_id=user_id,
                refresh_token_hash=self._hash(refresh_token),
                expires_at=expires_at,
            )
            self.db.add(session)
            self.db.commit()
            return session
        except Exception:
            self.db.rollback()
            logging.exception("Create user session failed")
            raise HTTPException(status_code=500, detail="Internal server error")

    def refresh(self, refresh_token: str):
        token_hash = self._hash(refresh_token)
        user_id = self.token_service.verify_refresh_token(refresh_token)
        now = get_utc_now()
        session = (
            self.db.query(UserSession)
            .filter(
                UserSession.refresh_token_hash == token_hash,
                UserSession.revoked_at.is_(None),
                UserSession.expires_at > now,
            )
            .first()
        )
        if not session or session.user_id != int(user_id):
            raise HTTPException(status_code=401, detail="Invalid refresh token")
        return int(user_id)

    def revoke(self, refresh_token: str):
        token_hash = self._hash(refresh_token)
        session = (
            self.db.query(UserSession)
            .filter(UserSession.refresh_token_hash == token_hash, UserSession.revoked_at.is_(None))
            .first()
        )
        if session:
            session.revoked_at = get_utc_now()
            self.db.commit()

    @staticmethod
    def _hash(token: str) -> str:
        return hashlib.sha256(token.encode("utf-8")).hexdigest()

def get_user_session_service(db: Session = Depends(get_db), token_service=Depends(get_token_service)):
    return UserSessionService(db, token_service)
