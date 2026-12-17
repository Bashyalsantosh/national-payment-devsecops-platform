import hashlib
import json
from datetime import UTC, datetime
from threading import Lock
from uuid import uuid4

from app.models.payment import PaymentStatus
from app.schemas.payment import PaymentRequest, PaymentResponse

# Temporary in-memory storage.
# PostgreSQL will replace this in a later phase.
payments: dict[str, PaymentResponse] = {}

# Idempotency key -> (request fingerprint, original payment response)
idempotency_records: dict[str, tuple[str, PaymentResponse]] = {}

# Protect payment creation and idempotency checks from concurrent requests.
payment_lock = Lock()


def create_payment(
    payment: PaymentRequest,
    idempotency_key: str,
) -> tuple[PaymentResponse, bool]:

    if payment.sender_id == payment.receiver_id:
        raise ValueError("Sender and receiver cannot be identical")

    if not idempotency_key.strip():
        raise ValueError("Idempotency key cannot be blank")

    # Generate a deterministic fingerprint for the request payload.
    payload = json.dumps(
        payment.model_dump(mode="json"),
        sort_keys=True,
        separators=(",", ":"),
    )

    fingerprint = hashlib.sha256(payload.encode("utf-8")).hexdigest()

    with payment_lock:
        existing_record = idempotency_records.get(idempotency_key)

        if existing_record is not None:
            existing_fingerprint, existing_response = existing_record

            if existing_fingerprint != fingerprint:
                raise ValueError(
                    "Idempotency key already used with a different request payload"
                )

            return existing_response, False

        transaction_id = str(uuid4())

        response = PaymentResponse(
            transaction_id=transaction_id,
            sender_id=payment.sender_id,
            receiver_id=payment.receiver_id,
            amount=payment.amount,
            currency=payment.currency,
            status=PaymentStatus.PENDING,
            created_at=datetime.now(UTC),
        )

        payments[transaction_id] = response

        idempotency_records[idempotency_key] = (
            fingerprint,
            response,
        )

        return response, True


def get_payment(transaction_id: str):
    with payment_lock:
        return payments.get(transaction_id)
