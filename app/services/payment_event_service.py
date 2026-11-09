import logging
from fastapi import Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.payment_events import PaymentEvent

class PaymentEventService:
    def __init__(self, db: Session):
        self.db = db

    def ingest_webhook(self, data):
        try:
            existing = self.db.query(PaymentEvent).filter(PaymentEvent.event_id == data.event_id).first()
            if existing:
                return {
                    "message": "Payment event already received",
                    "event": self._serialize_event(existing),
                }

            event = PaymentEvent(
                event_id=data.event_id.strip(),
                payment_gateway=data.payment_gateway.strip(),
                gateway_payment_id=data.gateway_payment_id.strip() if data.gateway_payment_id else None,
                event_type=data.event_type.strip(),
                payload=data.payload,
                status="received",
            )
            self.db.add(event)
            self.db.commit()
            self.db.refresh(event)
            return {
                "message": "Payment event recorded",
                "event": self._serialize_event(event),
            }
        except HTTPException:
            self.db.rollback()
            raise
        except IntegrityError:
            self.db.rollback()
            existing = self.db.query(PaymentEvent).filter(PaymentEvent.event_id == data.event_id).first()
            if existing:
                return {
                    "message": "Payment event already received",
                    "event": self._serialize_event(existing),
                }
            raise HTTPException(status_code=409, detail="Duplicate payment event")
        except Exception:
            self.db.rollback()
            logging.exception("Ingest payment event failed")
            raise HTTPException(status_code=500, detail="Internal server error")

    @staticmethod
    def _serialize_event(event: PaymentEvent):
        status = event.status
        if hasattr(status, "value"):
            status = status.value
        return {
            "id": event.id,
            "event_id": event.event_id,
            "payment_gateway": event.payment_gateway,
            "gateway_payment_id": event.gateway_payment_id,
            "event_type": event.event_type,
            "status": status,
            "processed_at": event.processed_at,
        }

def get_payment_event_service(db: Session = Depends(get_db)):
    return PaymentEventService(db)
