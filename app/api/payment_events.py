import logging
from fastapi import APIRouter, Depends, HTTPException
from app.schemas.payment_events import PaymentEventResultResponse, PaymentWebhookPayload
from app.services.payment_event_service import get_payment_event_service
from app.services.token_service import verify_webhook_secret

router = APIRouter(prefix="/webhooks/payments", tags=["Payment Webhooks"])
@router.post("/", response_model=PaymentEventResultResponse)
def ingest_payment_webhook(
    data: PaymentWebhookPayload,
    _: None = Depends(verify_webhook_secret),
    service=Depends(get_payment_event_service),
):
    try:
        return service.ingest_webhook(data)
    except HTTPException:
        raise
    except Exception:
        logging.exception("Payment webhook request failed")
        raise HTTPException(status_code=500, detail="Internal server error")
