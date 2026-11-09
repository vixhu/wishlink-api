import logging
import uuid
from fastapi import Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.payout_accounts import PayoutAccount
from app.services.user_service import get_user_service
from app.utils.text import strip_text

class PayoutAccountService:
    def __init__(self, db: Session, user_service):
        self.db = db
        self.user_service = user_service

    def list_mine(self, token: str):
        try:
            user = self.user_service.get_user_from_token(token)
            rows = (
                self.db.query(PayoutAccount)
                .filter(PayoutAccount.user_id == user.id)
                .order_by(PayoutAccount.id.desc())
                .all()
            )
            return {"accounts": [self._serialize_account(a) for a in rows]}
        except HTTPException:
            raise
        except Exception:
            logging.exception("List payout accounts failed")
            raise HTTPException(status_code=500, detail="Internal server error")

    def create(self, token: str, data):
        try:
            user = self.user_service.get_user_from_token(token)
            gateway_account_id = strip_text(data.gateway_account_id)
            if not gateway_account_id:
                raise HTTPException(status_code=422, detail="Gateway account id is required")

            if data.is_default:
                self._clear_default(user.id)

            account = PayoutAccount(
                user_id=user.id,
                gateway_account_id=gateway_account_id,
                account_type=data.account_type,
                account_last_four=strip_text(data.account_last_four) if data.account_last_four else None,
                verification_status="pending",
                is_default=data.is_default,
            )
            self.db.add(account)
            self.db.commit()
            self.db.refresh(account)
            return {
                "message": "Payout account created successfully",
                "account": self._serialize_account(account),
            }
        except HTTPException:
            self.db.rollback()
            raise
        except IntegrityError:
            self.db.rollback()
            raise HTTPException(status_code=409, detail="Gateway account id already exists")
        except Exception:
            self.db.rollback()
            logging.exception("Create payout account failed")
            raise HTTPException(status_code=500, detail="Internal server error")

    def update(self, token: str, account_id: int, data):
        try:
            user = self.user_service.get_user_from_token(token)
            account = self._get_owned_account(account_id, user.id)

            if data.is_default is not None:
                if data.is_default:
                    self._clear_default(user.id)
                account.is_default = data.is_default

            self.db.commit()
            self.db.refresh(account)
            return {
                "message": "Payout account updated successfully",
                "account": self._serialize_account(account),
            }
        except HTTPException:
            self.db.rollback()
            raise
        except Exception:
            self.db.rollback()
            logging.exception("Update payout account failed")
            raise HTTPException(status_code=500, detail="Internal server error")

    def delete(self, token: str, account_id: int):
        try:
            user = self.user_service.get_user_from_token(token)
            account = self._get_owned_account(account_id, user.id)
            self.db.delete(account)
            self.db.commit()
            return {"message": "Payout account deleted successfully"}
        except HTTPException:
            self.db.rollback()
            raise
        except Exception:
            self.db.rollback()
            logging.exception("Delete payout account failed")
            raise HTTPException(status_code=500, detail="Internal server error")

    def link_gateway_account(self, token: str, data):
        user = self.user_service.get_user_from_token(token)
        gateway_account_id = f"link_{user.id}_{uuid.uuid4().hex[:12]}"
        account = PayoutAccount(
            user_id=user.id,
            gateway_account_id=gateway_account_id,
            account_type=data.account_type,
            verification_status="pending",
            is_default=False,
        )
        self.db.add(account)
        self.db.commit()
        self.db.refresh(account)
        onboarding_url = f"https://dashboard.razorpay.com/route/onboarding/{gateway_account_id}"
        if data.return_url:
            onboarding_url = f"{onboarding_url}?return_url={data.return_url}"
        return {
            "message": "Payout account linking started",
            "account": self._serialize_account(account),
            "onboarding_url": onboarding_url,
        }

    def apply_verification_from_gateway(self, gateway_account_id: str, status: str):
        account = self.db.query(PayoutAccount).filter(PayoutAccount.gateway_account_id == gateway_account_id).first()
        if not account:
            return None
        if status not in {"pending", "verified", "rejected"}:
            return None
        account.verification_status = status
        self.db.commit()
        return account

    def get_owned_verified_account(self, user_id: int, payout_account_id: int) -> PayoutAccount:
        account = self._get_owned_account(payout_account_id, user_id)
        status = account.verification_status
        if hasattr(status, "value"):
            status = status.value
        if status != "verified":
            raise HTTPException(status_code=400, detail="Payout account is not verified")
        return account

    def _get_owned_account(self, account_id: int, user_id: int) -> PayoutAccount:
        account = self.db.query(PayoutAccount).filter(PayoutAccount.id == account_id).first()
        if not account:
            raise HTTPException(status_code=404, detail="Payout account not found")
        if account.user_id != user_id:
            raise HTTPException(status_code=403, detail="Not allowed to access this payout account")
        return account

    def _clear_default(self, user_id: int):
        rows = (
            self.db.query(PayoutAccount)
            .filter(PayoutAccount.user_id == user_id, PayoutAccount.is_default == True)  # noqa: E712
            .all()
        )
        for row in rows:
            row.is_default = False

    @staticmethod
    def _serialize_account(account: PayoutAccount):
        account_type = account.account_type
        verification_status = account.verification_status
        if hasattr(account_type, "value"):
            account_type = account_type.value
        if hasattr(verification_status, "value"):
            verification_status = verification_status.value
        return {
            "id": account.id,
            "user_id": account.user_id,
            "gateway_account_id": account.gateway_account_id,
            "account_type": account_type,
            "account_last_four": account.account_last_four,
            "verification_status": verification_status,
            "is_default": bool(account.is_default),
        }

def get_payout_account_service(
    db: Session = Depends(get_db),
    user_service=Depends(get_user_service),
):
    return PayoutAccountService(db, user_service)
