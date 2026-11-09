from sqlalchemy import BigInteger, Boolean, Column, DateTime, String
from app.database import Base
from app.utils.datetime_utils import get_utc_now

class EmailVerificationToken(Base):
    __tablename__ = "email_verification_tokens"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, nullable=False, index=True)
    token = Column(String(255), nullable=False, unique=True, index=True)
    expires_at = Column(DateTime, nullable=False)
    is_used = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime, nullable=False, default=get_utc_now)
