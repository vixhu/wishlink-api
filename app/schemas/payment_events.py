from datetime import datetime
from typing import Any
from pydantic import BaseModel, Field

class PaymentWebhookPayload(BaseModel):
    event_id: str = Field(min_length=1, max_length=150)
    payment_gateway: str = Field(min_length=1, max_length=50)
    gateway_payment_id: str | None = Field(default=None, max_length=150)
    event_type: str = Field(min_length=1, max_length=100)
    payload: dict[str, Any]

class PaymentEventResponse(BaseModel):
    id: int
    event_id: str
    payment_gateway: str
    gateway_payment_id: str | None = None
    event_type: str
    status: str
    processed_at: datetime | None = None

class PaymentEventResultResponse(BaseModel):
    message: str
    event: PaymentEventResponse
