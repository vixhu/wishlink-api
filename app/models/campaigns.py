from sqlalchemy import Column, String, Text, TIMESTAMP, DateTime, Enum, text
from sqlalchemy.dialects.mysql import BIGINT, CHAR
from app.database import Base


class Campaign(Base):
    __tablename__ = "campaigns"

    id = Column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    user_id = Column(BIGINT(unsigned=True), nullable=False)
    title = Column(String(200), nullable=False)
    slug = Column(String(255), unique=True, nullable=False)
    description = Column(Text, nullable=True)
    goal_amount = Column(BIGINT(unsigned=True), nullable=False)
    currency = Column(CHAR(3), nullable=False, server_default=text("'INR'"))
    product_url = Column(String(1000), nullable=True)
    status = Column(
        Enum(
            "draft",
            "active",
            "paused",
            "funded",
            "completed",
            "cancelled",
            name="campaign_status",
        ),
        nullable=False,
        server_default=text("'draft'"),
    )
    deadline = Column(DateTime, nullable=True)

    created_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
    created_by = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
    updated_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"))
    updated_by = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))

