from sqlalchemy import Column, String, Text, Boolean, TIMESTAMP, DateTime, Enum, text
from sqlalchemy.dialects.mysql import BIGINT, CHAR
from app.database import Base


class Contribution(Base):
    __tablename__ = "contributions"

    id = Column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    campaign_id = Column(BIGINT(unsigned=True), nullable=False)
    user_id = Column(BIGINT(unsigned=True), nullable=True)
    contributor_name = Column(String(150), nullable=True)
    contributor_email = Column(String(255), nullable=True)
    amount = Column(BIGINT(unsigned=True), nullable=False)
    currency = Column(CHAR(3), nullable=False, server_default=text("'INR'"))
    message = Column(Text, nullable=True)
    is_anonymous = Column(Boolean, nullable=False, server_default=text("0"))
    payment_status = Column(
        Enum("pending", "paid", "failed", name="contribution_payment_status"),
        nullable=False,
        server_default=text("'pending'"),
    )
    payment_gateway = Column(String(50), nullable=True)
    gateway_order_id = Column(String(150), unique=True, nullable=True)
    gateway_payment_id = Column(String(150), unique=True, nullable=True)
    idempotency_key = Column(String(100), unique=True, nullable=False)
    paid_at = Column(DateTime, nullable=True)

    created_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
    created_by = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
    updated_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"))
    updated_by = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))

    
