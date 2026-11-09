import logging
from sqlalchemy import func
from sqlalchemy.orm import Session
from app.models.campaign_images import CampaignImage
from app.models.campaigns import Campaign
from app.models.contributions import Contribution

PUBLIC_STATUSES = {"active", "paused", "funded", "completed"}
OWNER_EXTRA_STATUSES = {"draft", "cancelled"}


def campaign_status_value(campaign: Campaign) -> str:
    status = campaign.status
    if hasattr(status, "value"):
        return status.value
    return str(status)


def get_paid_totals(db: Session, campaign_id: int) -> tuple[int, int]:
    row = (
        db.query(
            func.coalesce(func.sum(Contribution.amount), 0),
            func.count(Contribution.id),
        )
        .filter(
            Contribution.campaign_id == campaign_id,
            Contribution.payment_status == "paid",
        )
        .first()
    )
    if not row:
        return 0, 0
    return int(row[0]), int(row[1])


def get_cover_image_url(db: Session, campaign_id: int) -> str | None:
    cover = (
        db.query(CampaignImage)
        .filter(CampaignImage.campaign_id == campaign_id, CampaignImage.is_cover == True)  # noqa: E712
        .first()
    )
    if cover:
        return cover.image_url
    first = (
        db.query(CampaignImage)
        .filter(CampaignImage.campaign_id == campaign_id)
        .order_by(CampaignImage.sort_order.asc(), CampaignImage.id.asc())
        .first()
    )
    return first.image_url if first else None


def build_campaign_stats(db: Session, campaign: Campaign) -> dict:
    raised, contributor_count = get_paid_totals(db, campaign.id)
    goal = campaign.goal_amount or 0
    percent = int((raised * 100) / goal) if goal > 0 else 0
  # days_left
    days_left = None
    if campaign.deadline:
        from app.utils.datetime_utils import get_utc_now
        delta = campaign.deadline - get_utc_now()
        days_left = max(0, delta.days)
    return {
        "raised_amount": raised,
        "contributor_count": contributor_count,
        "percent_funded": min(percent, 100),
        "cover_image_url": get_cover_image_url(db, campaign.id),
        "days_left": days_left,
    }


def sync_campaign_funded_status(db: Session, campaign_id: int) -> None:
    try:
        campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
        if not campaign:
            return
        status = campaign_status_value(campaign)
        if status not in {"active", "paused", "funded"}:
            return
        raised, _ = get_paid_totals(db, campaign_id)
        if raised >= campaign.goal_amount and status == "active":
            campaign.status = "funded"
            db.commit()
        elif raised < campaign.goal_amount and status == "funded":
            campaign.status = "active"
            db.commit()
    except Exception:
        logging.exception("Sync campaign funded status failed")
        db.rollback()
