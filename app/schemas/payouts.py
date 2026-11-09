from datetime import datetime
from pydantic import BaseModel, Field

class PayoutCreate(BaseModel):
    campaign_id: int = Field(gt=0)
    payout_account_id: int = Field(gt=0)
    amount: int = Field(gt=0)

class PayoutResponse(BaseModel):
    id: int
    campaign_id: int
    user_id: int
    payout_account_id: int
    amount: int
    gateway_payout_id: str | None = None
    status: str
    processed_at: datetime | None = None

class PayoutListResponse(BaseModel):
    payouts: list[PayoutResponse]

class PayoutResultResponse(BaseModel):
    message: str
    payout: PayoutResponse

class PayoutSubmitResponse(BaseModel):
    message: str
    payout: PayoutResponse
    gateway_payout_id: str | None = None
