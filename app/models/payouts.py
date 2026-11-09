from sqlalchemy import BigInteger, Column, DateTime, Enum, String, TIMESTAMP, text
from app.database import Base
from app.utils.datetime_utils import get_utc_now

class Payout(Base):
    __tablename__ = "payouts"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    campaign_id = Column(BigInteger, nullable=False)
    user_id = Column(BigInteger, nullable=False)
    payout_account_id = Column(BigInteger, nullable=False)
    amount = Column(BigInteger, nullable=False)
    gateway_payout_id = Column(String(150), unique=True, nullable=True)
    status = Column(Enum("pending", "processing", "paid", "failed", name="payout_status"), nullable=False, server_default=text("'pending'"))
    processed_at = Column(DateTime, nullable=True)
    created_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
    created_by = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
    updated_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"), onupdate=get_utc_now)
    updated_by = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
