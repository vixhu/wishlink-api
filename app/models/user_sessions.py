from sqlalchemy import Column, TIMESTAMP, DateTime, text
from sqlalchemy.dialects.mysql import BIGINT, CHAR
from app.database import Base

class UserSession(Base):
    __tablename__ = "user_sessions"

    id = Column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    user_id = Column(
        BIGINT(unsigned=True),
        nullable=False,
    )
    refresh_token_hash = Column(CHAR(64), unique=True, nullable=False)
    expires_at = Column(DateTime, nullable=False)
    revoked_at = Column(DateTime, nullable=True)
    created_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
