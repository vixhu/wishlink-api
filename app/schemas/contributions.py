from datetime import datetime
from pydantic import BaseModel, Field

class ContributionCreate(BaseModel):
    campaign_id: int = Field(gt=0)
    amount: int = Field(gt=0)
    currency: str = Field(default="INR", min_length=3, max_length=3)
    contributor_name: str | None = Field(default=None, max_length=150)
    contributor_email: str | None = Field(default=None, max_length=255)
    message: str | None = Field(default=None, max_length=65535)
    is_anonymous: bool = False
    idempotency_key: str = Field(min_length=1, max_length=100)
    payment_gateway: str | None = Field(default=None, max_length=50)

class ContributionResponse(BaseModel):
    id: int
    campaign_id: int
    user_id: int | None = None
    contributor_name: str | None = None
    contributor_email: str | None = None
    amount: int
    currency: str
    message: str | None = None
    is_anonymous: bool
    payment_status: str
    paid_at: datetime | None = None

class ContributionListResponse(BaseModel):
    contributions: list[ContributionResponse]

class ContributionResultResponse(BaseModel):
    message: str
    contribution: ContributionResponse

class CheckoutResponse(BaseModel):
    contribution_id: int
    amount: int
    currency: str
    gateway: str
    gateway_order_id: str | None = None
    razorpay_key_id: str = ""
    dev_mode: bool = False

class DevPaymentConfirm(BaseModel):
    gateway_payment_id: str | None = None
