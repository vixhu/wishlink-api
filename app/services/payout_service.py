import logging
from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.payouts import Payout
from app.services.campaign_service import get_campaign_service
from app.services.payout_account_service import get_payout_account_service
from app.services.user_service import get_user_service

class PayoutService:
    def __init__(
        self,
        db: Session,
        campaign_service,
        payout_account_service,
        user_service,
    ):
        self.db = db
        self.campaign_service = campaign_service
        self.payout_account_service = payout_account_service
        self.user_service = user_service

    def create(self, token: str, data):
        try:
            user = self.user_service.get_user_from_token(token)
            campaign = self.campaign_service.ensure_owner(data.campaign_id, user.id)
            self.payout_account_service.get_owned_verified_account(user.id, data.payout_account_id)

            if campaign.status not in {"funded", "completed"}:
                raise HTTPException(
                    status_code=400,
                    detail="Payouts are allowed only for funded or completed campaigns",
                )

            payout = Payout(
                campaign_id=data.campaign_id,
                user_id=user.id,
                payout_account_id=data.payout_account_id,
                amount=data.amount,
                status="pending",
            )
            self.db.add(payout)
            self.db.commit()
            self.db.refresh(payout)
            return {
                "message": "Payout created successfully",
                "payout": self._serialize_payout(payout),
            }
        except HTTPException:
            self.db.rollback()
            raise
        except Exception:
            self.db.rollback()
            logging.exception("Create payout failed")
            raise HTTPException(status_code=500, detail="Internal server error")

    def list_by_campaign(self, token: str, campaign_id: int):
        try:
            user = self.user_service.get_user_from_token(token)
            self.campaign_service.ensure_owner(campaign_id, user.id)
            rows = (
                self.db.query(Payout)
                .filter(Payout.campaign_id == campaign_id)
                .order_by(Payout.id.desc())
                .all()
            )
            return {"payouts": [self._serialize_payout(p) for p in rows]}
        except HTTPException:
            raise
        except Exception:
            logging.exception("List payouts failed")
            raise HTTPException(status_code=500, detail="Internal server error")

    @staticmethod
    def _serialize_payout(payout: Payout):
        status = payout.status
        if hasattr(status, "value"):
            status = status.value
        return {
            "id": payout.id,
            "campaign_id": payout.campaign_id,
            "user_id": payout.user_id,
            "payout_account_id": payout.payout_account_id,
            "amount": payout.amount,
            "gateway_payout_id": payout.gateway_payout_id,
            "status": status,
            "processed_at": payout.processed_at,
        }

def get_payout_service(
    db: Session = Depends(get_db),
    campaign_service=Depends(get_campaign_service),
    payout_account_service=Depends(get_payout_account_service),
    user_service=Depends(get_user_service),
):
    return PayoutService(db, campaign_service, payout_account_service, user_service)
