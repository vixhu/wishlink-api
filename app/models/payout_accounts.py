from sqlalchemy import BigInteger, Boolean, Column, Enum, String, TIMESTAMP, text
from app.database import Base
from app.utils.datetime_utils import get_utc_now

class PayoutAccount(Base):
    __tablename__ = "payout_accounts"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, nullable=False)
    gateway_account_id = Column(String(150), nullable=False)
    account_type = Column(Enum("bank", "upi", name="payout_account_type"), nullable=False)
    account_last_four = Column(String(4), nullable=True)
    verification_status = Column(Enum("pending", "verified", "rejected", name="payout_account_verification_status"), nullable=False, server_default=text("'pending'"))
    is_default = Column(Boolean, nullable=False, server_default=text("false"))
    created_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
    created_by = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
    updated_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"), onupdate=get_utc_now)
    updated_by = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
