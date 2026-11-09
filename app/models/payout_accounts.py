from sqlalchemy import Column, String, Boolean, TIMESTAMP, Enum, text
from sqlalchemy.dialects.mysql import BIGINT
from app.database import Base


class PayoutAccount(Base):
    __tablename__ = "payout_accounts"

    id = Column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    user_id = Column(BIGINT(unsigned=True), nullable=False)
    gateway_account_id = Column(String(150), nullable=False)
    account_type = Column(Enum("bank", "upi", name="payout_account_type"), nullable=False)
    account_last_four = Column(String(4), nullable=True)
    verification_status = Column(
        Enum("pending", "verified", "rejected", name="payout_account_verification_status"),
        nullable=False,
        server_default=text("'pending'"),
    )
    is_default = Column(Boolean, nullable=False, server_default=text("0"))

    created_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
    created_by = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
    updated_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"))
    updated_by = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))

    