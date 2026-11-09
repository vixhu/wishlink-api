import logging
from fastapi import APIRouter, Depends, Header, HTTPException, Request
from app.schemas.payment_events import PaymentEventResultResponse, PaymentWebhookPayload
from app.schemas.users import MessageResponse
from app.services.payment_event_service import get_payment_event_service
from app.services.payment_service import get_payment_service
from app.services.payout_account_service import get_payout_account_service
from app.services.payout_service import get_payout_service
from app.services.token_service import verify_webhook_secret

router = APIRouter(prefix="/webhooks/payments", tags=["Payment Webhooks"])

# post

@router.post("/", response_model=PaymentEventResultResponse)
def ingest_payment_webhook(
    data: PaymentWebhookPayload,
    _: None = Depends(verify_webhook_secret),
    service=Depends(get_payment_event_service),
    payment_service=Depends(get_payment_service),
):
    try:
        result = service.ingest_webhook(data)
        notes = data.payload.get("notes") if isinstance(data.payload, dict) else {}
        contribution_id = notes.get("contribution_id") if notes else None
        if contribution_id and data.gateway_payment_id:
            try:
                payment_service.mark_contribution_paid(
                    contribution_id=int(contribution_id),
                    gateway_payment_id=data.gateway_payment_id,
                    event_id=data.event_id,
                    payment_gateway=data.payment_gateway,
                    payload=data.payload,
                )
            except HTTPException:
                pass
        return result
    except HTTPException:
        raise
    except Exception:
        logging.exception("Payment webhook request failed")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.post("/razorpay", response_model=MessageResponse)
async def razorpay_payment_webhook(
    request: Request,
    x_razorpay_signature: str | None = Header(default=None),
    payment_service=Depends(get_payment_service),
):
    try:
        body = await request.body()
        payment_service.process_razorpay_webhook(body, x_razorpay_signature)
        return {"message": "Webhook processed"}
    except HTTPException:
        raise
    except Exception:
        logging.exception("Razorpay webhook failed")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.post("/razorpay/payouts", response_model=MessageResponse)
async def razorpay_payout_webhook(
    request: Request,
    x_razorpay_signature: str | None = Header(default=None),
    payment_service=Depends(get_payment_service),
    payout_service=Depends(get_payout_service),
    payout_account_service=Depends(get_payout_account_service),
):
    try:
        body = await request.body()
        result = payment_service.process_razorpay_payout_webhook(body, x_razorpay_signature)
        if result.get("fund_account_id"):
            payout_account_service.apply_verification_from_gateway(
                result["fund_account_id"],
                result.get("verification_status", "verified"),
            )
        if result.get("gateway_payout_id") and result.get("payout_status"):
            payout_service.apply_gateway_status(result["gateway_payout_id"], result["payout_status"])
        return {"message": "Payout webhook processed"}
    except HTTPException:
        raise
    except Exception:
        logging.exception("Razorpay payout webhook failed")
        raise HTTPException(status_code=500, detail="Internal server error")
