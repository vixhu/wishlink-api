import hashlib
import hmac
import json
import logging
import uuid
from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session
from app.config import settings
from app.database import get_db
from app.models.contributions import Contribution
from app.models.payment_events import PaymentEvent
from app.services.campaign_funding import sync_campaign_funded_status
from app.utils.datetime_utils import get_utc_now
from app.utils.text import strip_text

class PaymentService:
    def __init__(self, db: Session):
        self.db = db

    def create_checkout(self, contribution_id: int) -> dict:
        contribution = self.db.query(Contribution).filter(Contribution.id == contribution_id).first()
        if not contribution:
            raise HTTPException(status_code=404, detail="Contribution not found")
        status = contribution.payment_status
        if hasattr(status, "value"):
            status = status.value
        if status != "pending":
            raise HTTPException(status_code=400, detail="Contribution is not pending payment")
        if contribution.gateway_order_id:
            return self._checkout_response(contribution)

        gateway = "razorpay"
        if settings.payment_dev_mode or not settings.razorpay_key_id:
            order_id = f"dev_order_{contribution.id}_{uuid.uuid4().hex[:12]}"
        else:
            try:
                import razorpay
                client = razorpay.Client(auth=(settings.razorpay_key_id, settings.razorpay_key_secret))
                order = client.order.create({
                    "amount": contribution.amount,
                    "currency": contribution.currency,
                    "receipt": f"contrib_{contribution.id}",
                    "notes": {"contribution_id": str(contribution.id)},
                })
                order_id = order["id"]
            except Exception:
                logging.exception("Razorpay order create failed")
                raise HTTPException(status_code=502, detail="Payment gateway unavailable")

        contribution.gateway_order_id = order_id
        contribution.payment_gateway = gateway
        self.db.commit()
        self.db.refresh(contribution)
        return self._checkout_response(contribution)

    def _checkout_response(self, contribution: Contribution) -> dict:
        return {
            "contribution_id": contribution.id,
            "amount": contribution.amount,
            "currency": contribution.currency,
            "gateway": contribution.payment_gateway or "razorpay",
            "gateway_order_id": contribution.gateway_order_id,
            "razorpay_key_id": settings.razorpay_key_id if not settings.payment_dev_mode else "",
            "dev_mode": bool(settings.payment_dev_mode or not settings.razorpay_key_id),
        }

    def dev_confirm_payment(self, contribution_id: int, gateway_payment_id: str | None = None) -> dict:
        if not settings.payment_dev_mode and settings.razorpay_key_id:
            raise HTTPException(status_code=403, detail="Dev confirm not allowed when gateway is configured")
        payment_id = strip_text(gateway_payment_id) or f"dev_pay_{contribution_id}_{uuid.uuid4().hex[:8]}"
        return self.mark_contribution_paid(
            contribution_id=contribution_id,
            gateway_payment_id=payment_id,
            event_id=f"dev_{payment_id}",
            payment_gateway="dev",
        )

    def mark_contribution_paid(
        self,
        *,
        contribution_id: int | None = None,
        gateway_order_id: str | None = None,
        gateway_payment_id: str,
        event_id: str,
        payment_gateway: str,
        payload: dict | None = None,
    ) -> dict:
        contribution = None
        if contribution_id is not None:
            contribution = self.db.query(Contribution).filter(Contribution.id == contribution_id).first()
        elif gateway_order_id:
            contribution = (
                self.db.query(Contribution).filter(Contribution.gateway_order_id == gateway_order_id).first()
            )
        if not contribution:
            raise HTTPException(status_code=404, detail="Contribution not found for payment")

        existing_event = self.db.query(PaymentEvent).filter(PaymentEvent.event_id == event_id).first()
        if not existing_event:
            self.db.add(
                PaymentEvent(
                    event_id=event_id,
                    payment_gateway=payment_gateway,
                    gateway_payment_id=gateway_payment_id,
                    event_type="payment.captured",
                    payload=payload or {},
                    status="processed",
                    processed_at=get_utc_now(),
                )
            )

        pay_status = contribution.payment_status
        if hasattr(pay_status, "value"):
            pay_status = pay_status.value
        if pay_status != "paid":
            contribution.payment_status = "paid"
            contribution.gateway_payment_id = gateway_payment_id
            contribution.paid_at = get_utc_now()
            self.db.commit()
            sync_campaign_funded_status(self.db, contribution.campaign_id)
        else:
            self.db.commit()

        return {"message": "Payment applied", "contribution_id": contribution.id}

    def verify_razorpay_signature(self, body: bytes, signature: str | None) -> bool:
        secret = settings.razorpay_webhook_secret or settings.razorpay_key_secret
        if not secret or not signature:
            return False
        digest = hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()
        return hmac.compare_digest(digest, signature)

    def process_razorpay_webhook(self, body: bytes, signature: str | None) -> dict:
        if not self.verify_razorpay_signature(body, signature):
            raise HTTPException(status_code=401, detail="Invalid Razorpay signature")
        try:
            data = json.loads(body.decode("utf-8"))
        except json.JSONDecodeError:
            raise HTTPException(status_code=400, detail="Invalid JSON")

        event_id = data.get("event") or data.get("id") or uuid.uuid4().hex
        payload = data.get("payload", {})
        payment_entity = payload.get("payment", {}).get("entity", {})
        order_id = payment_entity.get("order_id")
        payment_id = payment_entity.get("id")
        if not order_id or not payment_id:
            raise HTTPException(status_code=400, detail="Unsupported webhook payload")

        existing = self.db.query(PaymentEvent).filter(PaymentEvent.event_id == event_id).first()
        if existing:
            return {"message": "Event already processed", "event_id": event_id}

        return self.mark_contribution_paid(
            gateway_order_id=order_id,
            gateway_payment_id=payment_id,
            event_id=event_id,
            payment_gateway="razorpay",
            payload=data,
        )

    def process_razorpay_payout_webhook(self, body: bytes, signature: str | None) -> dict:
        if not self.verify_razorpay_signature(body, signature):
            raise HTTPException(status_code=401, detail="Invalid Razorpay signature")
        data = json.loads(body.decode("utf-8"))
        payload = data.get("payload", {})
        event = data.get("event", "")

        fund_entity = payload.get("fund_account", {}).get("entity", {})
        if fund_entity:
            fund_id = fund_entity.get("id") or fund_entity.get("account_id")
            status = "verified" if event.endswith(".activated") else "pending"
            if event.endswith(".rejected") or event.endswith(".failed"):
                status = "rejected"
            return {"fund_account_id": fund_id, "verification_status": status}

        payout_entity = payload.get("payout", {}).get("entity", {})
        if payout_entity:
            payout_id = payout_entity.get("id")
            status_map = {
                "processed": "paid",
                "failed": "failed",
                "pending": "processing",
            }
            rz_status = payout_entity.get("status", "pending")
            return {
                "gateway_payout_id": payout_id,
                "payout_status": status_map.get(rz_status, "processing"),
            }
        return {}

def get_payment_service(db: Session = Depends(get_db)):
    return PaymentService(db)
