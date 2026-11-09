import logging
from fastapi import Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.campaign_images import CampaignImage
from app.models.campaigns import Campaign
from app.schemas.campaigns import CAMPAIGN_STATUSES
from app.services.user_service import get_user_service
from app.services.campaign_funding import PUBLIC_STATUSES, build_campaign_stats, campaign_status_value
from app.utils.datetime_utils import get_utc_now
from app.utils.text import slugify, strip_and_lower, strip_text

TERMINAL_STATUSES = {"completed", "cancelled"}
OWNER_TRANSITIONS = {
    "draft": {"active", "cancelled"},
    "active": {"paused", "cancelled"},
    "paused": {"active", "cancelled"},
    "funded": {"completed", "cancelled"},
}

class CampaignService:
    def __init__(self, db: Session, user_service):
        self.db = db
        self.user_service = user_service

    def get_by_slug(self, slug: str, token: str | None = None):
        try:
            slug = (slug or "").strip().lower()
            campaign = self.db.query(Campaign).filter(Campaign.slug == slug).first()
            if not campaign:
                raise HTTPException(status_code=404, detail="Campaign not found")
            owner_id = None
            if token:
                try:
                    owner_id = self.user_service.get_user_from_token(token).id
                except HTTPException:
                    owner_id = None
            if not self._can_view_campaign(campaign, owner_id):
                raise HTTPException(status_code=404, detail="Campaign not found")
            return self._serialize_campaign(campaign, include_stats=True)
        except HTTPException:
            raise
        except Exception:
            logging.exception("Get campaign by slug failed")
            raise HTTPException(status_code=500, detail="Internal server error")

    def list_mine(self, token: str):
        try:
            user = self.user_service.get_user_from_token(token)
            rows = (
                self.db.query(Campaign)
                .filter(Campaign.user_id == user.id)
                .order_by(Campaign.id.desc())
                .all()
            )
            return {"campaigns": [self._serialize_campaign(c, include_stats=True) for c in rows]}
        except HTTPException:
            raise
        except Exception:
            logging.exception("List campaigns failed")
            raise HTTPException(status_code=500, detail="Internal server error")

    def create(self, token: str, data):
        try:
            user = self.user_service.get_user_from_token(token)
            title = strip_text(data.title)
            if not title:
                raise HTTPException(status_code=422, detail="Title is required")

            slug = self._unique_slug(title)
            campaign = Campaign(
                user_id=user.id,
                title=title,
                slug=slug,
                description=data.description,
                goal_amount=data.goal_amount,
                currency=(data.currency or "INR").upper(),
                product_url=strip_text(data.product_url) if data.product_url else None,
                status="draft",
                deadline=data.deadline,
            )
            self.db.add(campaign)
            self.db.flush()
            if data.cover_image_url is not None:
                self._sync_cover_image(campaign.id, data.cover_image_url)
            self.db.commit()
            self.db.refresh(campaign)
            return {
                "message": "Campaign created successfully",
                "campaign": self._serialize_campaign(campaign, include_stats=True),
            }
        except HTTPException:
            self.db.rollback()
            raise
        except IntegrityError:
            self.db.rollback()
            raise HTTPException(status_code=409, detail="Campaign slug conflict")
        except Exception:
            self.db.rollback()
            logging.exception("Create campaign failed")
            raise HTTPException(status_code=500, detail="Internal server error")

    def update(self, token: str, campaign_id: int, data):
        try:
            user = self.user_service.get_user_from_token(token)
            campaign = self._get_owned_campaign(campaign_id, user.id)

            if campaign.status in TERMINAL_STATUSES:
                raise HTTPException(status_code=400, detail="Cannot update a completed or cancelled campaign")

            if data.title is not None:
                title = strip_text(data.title)
                if not title:
                    raise HTTPException(status_code=422, detail="Title is required")
                campaign.title = title

            if data.description is not None:
                campaign.description = data.description
            if data.goal_amount is not None:
                campaign.goal_amount = data.goal_amount
            if data.currency is not None:
                campaign.currency = data.currency.upper()
            if data.product_url is not None:
                campaign.product_url = strip_text(data.product_url) or None
            if data.deadline is not None:
                campaign.deadline = data.deadline

            if data.status is not None:
                self._apply_status_transition(campaign, data.status)

            if data.cover_image_url is not None:
                self._sync_cover_image(campaign.id, data.cover_image_url)

            self.db.commit()
            self.db.refresh(campaign)
            return {
                "message": "Campaign updated successfully",
                "campaign": self._serialize_campaign(campaign, include_stats=True),
            }
        except HTTPException:
            self.db.rollback()
            raise
        except Exception:
            self.db.rollback()
            logging.exception("Update campaign failed")
            raise HTTPException(status_code=500, detail="Internal server error")

    def delete(self, token: str, campaign_id: int):
        try:
            user = self.user_service.get_user_from_token(token)
            campaign = self._get_owned_campaign(campaign_id, user.id)

            if campaign.status == "draft":
                self.db.delete(campaign)
                self.db.commit()
                return {"message": "Campaign deleted successfully"}

            if campaign.status in TERMINAL_STATUSES:
                raise HTTPException(status_code=400, detail="Campaign is already closed")

            campaign.status = "cancelled"
            self.db.commit()
            return {"message": "Campaign cancelled successfully"}
        except HTTPException:
            self.db.rollback()
            raise
        except Exception:
            self.db.rollback()
            logging.exception("Delete campaign failed")
            raise HTTPException(status_code=500, detail="Internal server error")

    def list_public(self, limit: int = 50):
        rows = (
            self.db.query(Campaign)
            .filter(Campaign.status.in_(list(PUBLIC_STATUSES)))
            .order_by(Campaign.id.desc())
            .limit(min(limit, 100))
            .all()
        )
        return {"campaigns": [self._serialize_campaign(c, include_stats=True) for c in rows]}

    def list_by_username(self, username: str):
        user = self.user_service.find_user_by_username(strip_and_lower(username))
        if not user or not user.is_active:
            raise HTTPException(status_code=404, detail="User not found")
        rows = (
            self.db.query(Campaign)
            .filter(Campaign.user_id == user.id, Campaign.status.in_(list(PUBLIC_STATUSES)))
            .order_by(Campaign.id.desc())
            .all()
        )
        return {"campaigns": [self._serialize_campaign(c, include_stats=True) for c in rows]}

    def get_by_id(self, token: str, campaign_id: int):
        user = self.user_service.get_user_from_token(token)
        campaign = self._get_owned_campaign(campaign_id, user.id)
        return self._serialize_campaign(campaign, include_stats=True)

    def get_campaign_entity(self, campaign_id: int) -> Campaign:
        campaign = self.db.query(Campaign).filter(Campaign.id == campaign_id).first()
        if not campaign:
            raise HTTPException(status_code=404, detail="Campaign not found")
        return campaign

    def ensure_owner(self, campaign_id: int, user_id: int) -> Campaign:
        return self._get_owned_campaign(campaign_id, user_id)

    def _get_owned_campaign(self, campaign_id: int, user_id: int) -> Campaign:
        campaign = self.get_campaign_entity(campaign_id)
        if campaign.user_id != user_id:
            raise HTTPException(status_code=403, detail="Not allowed to modify this campaign")
        return campaign

    def _apply_status_transition(self, campaign: Campaign, new_status: str):
        new_status = new_status.strip().lower()
        if new_status not in CAMPAIGN_STATUSES:
            raise HTTPException(status_code=422, detail="Invalid campaign status")

        if new_status == campaign.status:
            return

        allowed = OWNER_TRANSITIONS.get(campaign.status, set())
        if new_status not in allowed:
            raise HTTPException(
                status_code=400,
                detail=f"Cannot transition from {campaign.status} to {new_status}",
            )
        campaign.status = new_status

    def _sync_cover_image(self, campaign_id: int, image_url: str | None):
        url = strip_text(image_url)
        cover = (
            self.db.query(CampaignImage)
            .filter(CampaignImage.campaign_id == campaign_id, CampaignImage.is_cover == True)  # noqa: E712
            .first()
        )
        if not url:
            if cover:
                self.db.delete(cover)
            return
        if len(url) > 500:
            raise HTTPException(status_code=422, detail="Cover image URL must be at most 500 characters")
        if cover:
            cover.image_url = url
        else:
            self.db.add(
                CampaignImage(
                    campaign_id=campaign_id,
                    image_url=url,
                    is_cover=True,
                    sort_order=0,
                )
            )

    def _unique_slug(self, title: str) -> str:
        base = slugify(title)
        candidate = base
        suffix = 0
        while self.db.query(Campaign).filter(Campaign.slug == candidate).first():
            suffix += 1
            candidate = f"{base}-{suffix}"
            if len(candidate) > 255:
                candidate = candidate[:255]
        return candidate

    def _can_view_campaign(self, campaign: Campaign, viewer_user_id: int | None) -> bool:
        status = campaign_status_value(campaign)
        if viewer_user_id is not None and campaign.user_id == viewer_user_id:
            return True
        return status in PUBLIC_STATUSES

    def _serialize_campaign(self, campaign: Campaign, include_stats: bool = False):
        status = campaign_status_value(campaign)
        data = {
            "id": campaign.id,
            "user_id": campaign.user_id,
            "title": campaign.title,
            "slug": campaign.slug,
            "description": campaign.description,
            "goal_amount": campaign.goal_amount,
            "currency": campaign.currency,
            "product_url": campaign.product_url,
            "status": status,
            "deadline": campaign.deadline,
            "raised_amount": 0,
            "contributor_count": 0,
            "percent_funded": 0,
            "cover_image_url": None,
            "days_left": None,
        }
        if include_stats:
            data.update(build_campaign_stats(self.db, campaign))
        return data

def get_campaign_service(
    db: Session = Depends(get_db),
    user_service=Depends(get_user_service),
):
    return CampaignService(db, user_service)
