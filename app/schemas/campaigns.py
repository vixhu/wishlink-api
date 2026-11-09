from datetime import datetime
from pydantic import BaseModel, Field

CAMPAIGN_STATUSES = (
    "draft",
    "active",
    "paused",
    "funded",
    "completed",
    "cancelled",
)

class CampaignCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=65535)
    goal_amount: int = Field(gt=0)
    currency: str = Field(default="INR", min_length=3, max_length=3)
    product_url: str | None = Field(default=None, max_length=1000)
    cover_image_url: str | None = Field(default=None, max_length=500)
    deadline: datetime | None = None

class CampaignUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=65535)
    goal_amount: int | None = Field(default=None, gt=0)
    currency: str | None = Field(default=None, min_length=3, max_length=3)
    product_url: str | None = Field(default=None, max_length=1000)
    cover_image_url: str | None = Field(default=None, max_length=500)
    status: str | None = Field(default=None, max_length=20)
    deadline: datetime | None = None

class CampaignResponse(BaseModel):
    id: int
    user_id: int
    title: str
    slug: str
    description: str | None = None
    goal_amount: int
    currency: str
    product_url: str | None = None
    status: str
    deadline: datetime | None = None
    raised_amount: int = 0
    contributor_count: int = 0
    percent_funded: int = 0
    cover_image_url: str | None = None
    days_left: int | None = None

class CampaignListResponse(BaseModel):
    campaigns: list[CampaignResponse]

class CampaignResultResponse(BaseModel):
    message: str
    campaign: CampaignResponse
