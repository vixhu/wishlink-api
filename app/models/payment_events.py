from sqlalchemy import BigInteger, Column, DateTime, Enum, JSON, String, TIMESTAMP, text
from app.database import Base
from app.utils.datetime_utils import get_utc_now

class PaymentEvent(Base):
    __tablename__ = "payment_events"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    event_id = Column(String(150), unique=True, nullable=False)
    payment_gateway = Column(String(50), nullable=False)
    gateway_payment_id = Column(String(150), nullable=True)
    event_type = Column(String(100), nullable=False)
    payload = Column(JSON, nullable=False)
    status = Column(Enum("received", "processed", "failed", name="payment_event_status"), nullable=False, server_default=text("'received'"))
    created_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
    created_by = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
    updated_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"), onupdate=get_utc_now)
    updated_by = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
    processed_at = Column(DateTime, nullable=True)
