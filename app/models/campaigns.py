from sqlalchemy import BigInteger, CHAR, Column, DateTime, Enum, String, Text, TIMESTAMP, text
from app.database import Base
from app.utils.datetime_utils import get_utc_now

class Campaign(Base):
    __tablename__ = "campaigns"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, nullable=False)
    title = Column(String(200), nullable=False)
    slug = Column(String(255), unique=True, nullable=False)
    description = Column(Text, nullable=True)
    goal_amount = Column(BigInteger, nullable=False)
    currency = Column(CHAR(3), nullable=False, server_default=text("'INR'"))
    product_url = Column(String(1000), nullable=True)
    status = Column(Enum("draft", "active", "paused", "funded", "completed", "cancelled", name="campaign_status"), nullable=False, server_default=text("'draft'"))
    deadline = Column(DateTime, nullable=True)
    created_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
    created_by = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
    updated_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"), onupdate=get_utc_now)
    updated_by = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
