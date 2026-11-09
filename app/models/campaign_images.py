from sqlalchemy import BigInteger, Boolean, Column, Integer, String, TIMESTAMP, text
from app.database import Base
from app.utils.datetime_utils import get_utc_now

class CampaignImage(Base):
    __tablename__ = "campaign_images"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    campaign_id = Column(BigInteger, nullable=False)
    image_url = Column(String(500), nullable=False)
    is_cover = Column(Boolean, nullable=False, server_default=text("false"))
    sort_order = Column(Integer, nullable=False, server_default=text("0"))
    created_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
    created_by = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
    updated_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"), onupdate=get_utc_now)
    updated_by = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
