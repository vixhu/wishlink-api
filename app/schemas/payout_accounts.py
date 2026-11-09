from pydantic import BaseModel, Field

class PayoutAccountCreate(BaseModel):
    gateway_account_id: str = Field(min_length=1, max_length=150)
    account_type: str = Field(pattern="^(bank|upi)$")
    account_last_four: str | None = Field(default=None, max_length=4)
    is_default: bool = False

class PayoutAccountUpdate(BaseModel):
    is_default: bool | None = None

class PayoutAccountLinkRequest(BaseModel):
    account_type: str = Field(pattern="^(bank|upi)$")
    return_url: str | None = Field(default=None, max_length=500)

class PayoutAccountResponse(BaseModel):
    id: int
    user_id: int
    gateway_account_id: str
    account_type: str
    account_last_four: str | None = None
    verification_status: str
    is_default: bool

class PayoutAccountListResponse(BaseModel):
    accounts: list[PayoutAccountResponse]

class PayoutAccountResultResponse(BaseModel):
    message: str
    account: PayoutAccountResponse

class PayoutAccountLinkResponse(BaseModel):
    message: str
    account: PayoutAccountResponse
    onboarding_url: str
