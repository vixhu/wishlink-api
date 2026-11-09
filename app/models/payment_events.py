from sqlalchemy import Column, String, TIMESTAMP, DateTime, Enum, text
from sqlalchemy.dialects.mysql import BIGINT, JSON
from app.database import Base

class PaymentEvent(Base):
    __tablename__ = "payment_events"

    id = Column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    event_id = Column(String(150), unique=True, nullable=False)
    payment_gateway = Column(String(50), nullable=False)
    gateway_payment_id = Column(String(150), nullable=True)
    event_type = Column(String(100), nullable=False)
    payload = Column(JSON, nullable=False)
    status = Column(
        Enum("received", "processed", "failed", name="payment_event_status"),
        nullable=False,
        server_default=text("'received'"),
    )
    processed_at = Column(DateTime, nullable=True)
    
    created_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
    created_by = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
    updated_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"))
    updated_by = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
    
