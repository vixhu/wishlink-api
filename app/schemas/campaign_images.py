from pydantic import BaseModel, Field

class CampaignImageCreate(BaseModel):
    image_url: str = Field(min_length=1, max_length=500)
    is_cover: bool = False
    sort_order: int = 0

class CampaignImageUpdate(BaseModel):
    image_url: str | None = Field(default=None, min_length=1, max_length=500)
    is_cover: bool | None = None
    sort_order: int | None = None

class CampaignImageResponse(BaseModel):
    id: int
    campaign_id: int
    image_url: str
    is_cover: bool
    sort_order: int

class CampaignImageListResponse(BaseModel):
    images: list[CampaignImageResponse]

class CampaignImageResultResponse(BaseModel):
    message: str
    image: CampaignImageResponse
