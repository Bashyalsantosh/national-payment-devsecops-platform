from fastapi import APIRouter, Header, HTTPException, status

from app.schemas.payment import PaymentRequest, PaymentResponse
from app.services.payment_service import create_payment as process_payment
from app.services.payment_service import get_payment as find_payment

router = APIRouter(prefix="/payments", tags=["Payments"])


@router.post("", response_model=PaymentResponse)
def create_payment(
    payment: PaymentRequest,
    idempotency_key: str = Header(
        ...,
        alias="Idempotency-Key",
        min_length=1,
        max_length=255,
    ),
):
    try:
        result, created = process_payment(payment, idempotency_key)

        response_status = status.HTTP_201_CREATED if created else status.HTTP_200_OK

        from fastapi.responses import JSONResponse

        return JSONResponse(
            status_code=response_status,
            content=result.model_dump(mode="json"),
        )

    except ValueError as error:
        if "Idempotency key already used" in str(error):
            raise HTTPException(
                status_code=409,
                detail=str(error),
            ) from error

        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error


@router.get("/{transaction_id}", response_model=PaymentResponse)
def get_payment(transaction_id: str):

    payment = find_payment(transaction_id)

    if payment is None:
        raise HTTPException(
            status_code=404,
            detail="Transaction not found",
        )

    return payment
