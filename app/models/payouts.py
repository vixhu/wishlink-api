from sqlalchemy import Column, String, TIMESTAMP, DateTime, Enum, text
from sqlalchemy.dialects.mysql import BIGINT
from app.database import Base


class Payout(Base):
    __tablename__ = "payouts"

    id = Column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    campaign_id = Column(BIGINT(unsigned=True), nullable=False)
    user_id = Column(BIGINT(unsigned=True), nullable=False)
    payout_account_id = Column(BIGINT(unsigned=True), nullable=False)
    amount = Column(BIGINT(unsigned=True), nullable=False)
    gateway_payout_id = Column(String(150), unique=True, nullable=True)
    status = Column(
        Enum("pending", "processing", "paid", "failed", name="payout_status"),
        nullable=False,
        server_default=text("'pending'"),
    )
    processed_at = Column(DateTime, nullable=True)

    created_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
    created_by = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
    updated_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"))
    updated_by = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
    

  
