from uuid import uuid4
from datetime import datetime, timezone

from app.models.payment import PaymentStatus
from app.schemas.payment import PaymentRequest, PaymentResponse


# Temporary in-memory storage.
# PostgreSQL will replace this in a later phase.
payments: dict[str, PaymentResponse] = {}


def create_payment(payment: PaymentRequest) -> PaymentResponse:

    if payment.sender_id == payment.receiver_id:
        raise ValueError(
            "Sender and receiver cannot be identical"
        )

    transaction_id = str(uuid4())

    response = PaymentResponse(
        transaction_id=transaction_id,
        sender_id=payment.sender_id,
        receiver_id=payment.receiver_id,
        amount=payment.amount,
        currency=payment.currency,
        status=PaymentStatus.PENDING,
        created_at=datetime.now(timezone.utc)
    )

    payments[transaction_id] = response

    return response


def get_payment(transaction_id: str):
    return payments.get(transaction_id)
