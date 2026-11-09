from sqlalchemy import BigInteger, Boolean, CHAR, Column, DateTime, Enum, String, Text, TIMESTAMP, text
from app.database import Base
from app.utils.datetime_utils import get_utc_now

class Contribution(Base):
    __tablename__ = "contributions"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    campaign_id = Column(BigInteger, nullable=False)
    user_id = Column(BigInteger, nullable=True)
    contributor_name = Column(String(150), nullable=True)
    contributor_email = Column(String(255), nullable=True)
    amount = Column(BigInteger, nullable=False)
    currency = Column(CHAR(3), nullable=False, server_default=text("'INR'"))
    message = Column(Text, nullable=True)
    is_anonymous = Column(Boolean, nullable=False, server_default=text("false"))
    payment_status = Column(Enum("pending", "paid", "failed", name="contribution_payment_status"), nullable=False, server_default=text("'pending'"))
    payment_gateway = Column(String(50), nullable=True)
    gateway_order_id = Column(String(150), unique=True, nullable=True)
    gateway_payment_id = Column(String(150), unique=True, nullable=True)
    idempotency_key = Column(String(100), unique=True, nullable=False)
    paid_at = Column(DateTime, nullable=True)
    created_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
    created_by = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
    updated_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"), onupdate=get_utc_now)
    updated_by = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
