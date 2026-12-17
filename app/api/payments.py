from fastapi import APIRouter, HTTPException

from app.schemas.payment import PaymentRequest, PaymentResponse
from app.services.payment_service import create_payment as process_payment
from app.services.payment_service import get_payment as find_payment

router = APIRouter(prefix="/payments", tags=["Payments"])


@router.post(
    "",
    response_model=PaymentResponse,
    status_code=201
)
def create_payment(payment: PaymentRequest):

    try:
        return process_payment(payment)

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@router.get(
    "/{transaction_id}",
    response_model=PaymentResponse
)
def get_payment(transaction_id: str):

    payment = find_payment(transaction_id)

    if payment is None:
        raise HTTPException(
            status_code=404,
            detail="Transaction not found"
        )

    return payment
