import logging
from fastapi import Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.contributions import Contribution
from app.services.campaign_service import get_campaign_service
from app.services.user_service import get_user_service
from app.services.validation_service import get_validation_service
from app.services.campaign_funding import campaign_status_value
from app.utils.datetime_utils import get_utc_now
from app.utils.text import strip_and_lower, strip_text

class ContributionService:
    def __init__(
        self,
        db: Session,
        campaign_service,
        user_service,
        validation_service,
    ):
        self.db = db
        self.campaign_service = campaign_service
        self.user_service = user_service
        self.validation_service = validation_service

    def create(self, data, token: str | None):
        try:
            campaign = self.campaign_service.get_campaign_entity(data.campaign_id)
            if campaign_status_value(campaign) != "active":
                raise HTTPException(status_code=400, detail="Campaign is not accepting contributions")
            if campaign.deadline and campaign.deadline < get_utc_now():
                raise HTTPException(status_code=400, detail="Campaign deadline has passed")

            user_id = None
            contributor_name = strip_text(data.contributor_name)
            contributor_email = strip_text(data.contributor_email)

            if token:
                user = self.user_service.get_user_from_token(token)
                user_id = user.id
                if not data.is_anonymous:
                    contributor_name = contributor_name or user.full_name or user.username
                    contributor_email = contributor_email or user.email
            else:
                if data.is_anonymous:
                    contributor_name = None
                    contributor_email = None
                else:
                    if not contributor_name:
                        raise HTTPException(status_code=422, detail="Contributor name is required for guests")
                    if contributor_email:
                        contributor_email = self.validation_service.check_email_validity(contributor_email)

            existing = (
                self.db.query(Contribution)
                .filter(Contribution.idempotency_key == data.idempotency_key.strip())
                .first()
            )
            if existing:
                return {
                    "message": "Contribution already recorded",
                    "contribution": self._serialize_contribution(existing, public=True),
                }

            contribution = Contribution(
                campaign_id=data.campaign_id,
                user_id=user_id,
                contributor_name=contributor_name,
                contributor_email=strip_and_lower(contributor_email) if contributor_email else None,
                amount=data.amount,
                currency=(data.currency or "INR").upper(),
                message=data.message,
                is_anonymous=data.is_anonymous,
                payment_status="pending",
                payment_gateway=strip_text(data.payment_gateway) if data.payment_gateway else None,
                idempotency_key=data.idempotency_key.strip(),
            )
            self.db.add(contribution)
            self.db.commit()
            self.db.refresh(contribution)
            return {
                "message": "Contribution created successfully",
                "contribution": self._serialize_contribution(contribution, public=True),
            }
        except HTTPException:
            self.db.rollback()
            raise
        except IntegrityError:
            self.db.rollback()
            raise HTTPException(status_code=409, detail="Duplicate contribution")
        except Exception:
            self.db.rollback()
            logging.exception("Create contribution failed")
            raise HTTPException(status_code=500, detail="Internal server error")

    def list_by_campaign(self, campaign_id: int, token: str | None = None):
        try:
            campaign = self.campaign_service.get_campaign_entity(campaign_id)
            viewer_is_owner = False
            if token:
                try:
                    user = self.user_service.get_user_from_token(token)
                    viewer_is_owner = user.id == campaign.user_id
                except HTTPException:
                    viewer_is_owner = False

            query = self.db.query(Contribution).filter(Contribution.campaign_id == campaign_id)
            if not viewer_is_owner:
                query = query.filter(Contribution.payment_status == "paid")
            rows = query.order_by(Contribution.id.desc()).all()

            items = []
            for row in rows:
                items.append(self._serialize_contribution(row, public=not viewer_is_owner))
            return {"contributions": items}
        except HTTPException:
            raise
        except Exception:
            logging.exception("List contributions failed")
            raise HTTPException(status_code=500, detail="Internal server error")

    def list_mine(self, token: str):
        user = self.user_service.get_user_from_token(token)
        rows = (
            self.db.query(Contribution)
            .filter(Contribution.user_id == user.id)
            .order_by(Contribution.id.desc())
            .all()
        )
        return {"contributions": [self._serialize_contribution(r, public=False) for r in rows]}

    def list_for_owner_campaign(self, token: str, campaign_id: int):
        user = self.user_service.get_user_from_token(token)
        campaign = self.campaign_service.get_campaign_entity(campaign_id)
        if campaign.user_id != user.id:
            raise HTTPException(status_code=403, detail="Not allowed")
        rows = (
            self.db.query(Contribution)
            .filter(Contribution.campaign_id == campaign_id)
            .order_by(Contribution.id.desc())
            .all()
        )
        return {"contributions": [self._serialize_contribution(r, public=False) for r in rows]}

    def get_by_id(self, contribution_id: int, token: str | None):
        try:
            contribution = self.db.query(Contribution).filter(Contribution.id == contribution_id).first()
            if not contribution:
                raise HTTPException(status_code=404, detail="Contribution not found")

            campaign = self.campaign_service.get_campaign_entity(contribution.campaign_id)
            if token:
                user = self.user_service.get_user_from_token(token)
                if user.id == campaign.user_id or contribution.user_id == user.id:
                    return self._serialize_contribution(contribution, public=False)

            if contribution.payment_status != "paid":
                raise HTTPException(status_code=404, detail="Contribution not found")

            return self._serialize_contribution(contribution, public=True)
        except HTTPException:
            raise
        except Exception:
            logging.exception("Get contribution failed")
            raise HTTPException(status_code=500, detail="Internal server error")

    def _serialize_contribution(self, contribution: Contribution, public: bool):
        payment_status = contribution.payment_status
        if hasattr(payment_status, "value"):
            payment_status = payment_status.value

        data = {
            "id": contribution.id,
            "campaign_id": contribution.campaign_id,
            "user_id": contribution.user_id,
            "amount": contribution.amount,
            "currency": contribution.currency,
            "message": contribution.message if not (public and contribution.is_anonymous) else None,
            "is_anonymous": bool(contribution.is_anonymous),
            "payment_status": payment_status,
            "paid_at": contribution.paid_at,
        }
        if contribution.is_anonymous and public:
            data["contributor_name"] = None
            data["contributor_email"] = None
        else:
            data["contributor_name"] = contribution.contributor_name
            data["contributor_email"] = contribution.contributor_email
        return data

def get_contribution_service(
    db: Session = Depends(get_db),
    campaign_service=Depends(get_campaign_service),
    user_service=Depends(get_user_service),
    validation_service=Depends(get_validation_service),
):
    return ContributionService(db, campaign_service, user_service, validation_service)
