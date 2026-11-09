from sqlalchemy import Column, String, Boolean, Integer, TIMESTAMP, text
from sqlalchemy.dialects.mysql import BIGINT
from app.database import Base


class CampaignImage(Base):
    __tablename__ = "campaign_images"

    id = Column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    campaign_id = Column(BIGINT(unsigned=True), nullable=False)
    image_url = Column(String(500), nullable=False)
    is_cover = Column(Boolean, nullable=False, server_default=text("0"))
    sort_order = Column(Integer, nullable=False, server_default=text("0"))

    created_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
    created_by = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
    updated_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"))
    updated_by = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
