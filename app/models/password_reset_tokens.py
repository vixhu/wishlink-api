from sqlalchemy import BigInteger, Boolean, Column, DateTime, String
from app.database import Base
from app.utils.datetime_utils import get_utc_now

class PasswordResetToken(Base):
    __tablename__ = "password_reset_tokens"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, nullable=False)
    reset_token = Column(String(255), nullable=False, index=True)
    expires_at = Column(DateTime, nullable=False)
    is_used = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime, nullable=False, default=get_utc_now)
    created_by = Column(BigInteger, nullable=False)
    updated_at = Column(DateTime, nullable=True, onupdate=get_utc_now)
