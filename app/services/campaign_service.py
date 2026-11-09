import logging
from fastapi import Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.campaigns import Campaign
from app.schemas.campaigns import CAMPAIGN_STATUSES
from app.services.user_service import get_user_service
from app.utils.text import slugify, strip_text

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

    def get_by_slug(self, slug: str):
        try:
            slug = (slug or "").strip().lower()
            campaign = self.db.query(Campaign).filter(Campaign.slug == slug).first()
            if not campaign:
                raise HTTPException(status_code=404, detail="Campaign not found")
            return self._serialize_campaign(campaign)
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
            return {"campaigns": [self._serialize_campaign(c) for c in rows]}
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
            self.db.commit()
            self.db.refresh(campaign)
            return {
                "message": "Campaign created successfully",
                "campaign": self._serialize_campaign(campaign),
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

            self.db.commit()
            self.db.refresh(campaign)
            return {
                "message": "Campaign updated successfully",
                "campaign": self._serialize_campaign(campaign),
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

    @staticmethod
    def _serialize_campaign(campaign: Campaign):
        status = campaign.status
        if hasattr(status, "value"):
            status = status.value
        return {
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
        }

def get_campaign_service(
    db: Session = Depends(get_db),
    user_service=Depends(get_user_service),
):
    return CampaignService(db, user_service)
