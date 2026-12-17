from uuid import uuid4
from datetime import datetime, timezone
from decimal import Decimal
from enum import Enum

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(
    title="National Payment DevSecOps Platform",
    description="Educational payment API with security-first development",
    version="1.0.0"
)


class PaymentStatus(str, Enum):
    PENDING = "PENDING"


class PaymentRequest(BaseModel):
    sender_id: str = Field(min_length=3, max_length=50)
    receiver_id: str = Field(min_length=3, max_length=50)
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    currency: str = Field(default="NPR", pattern="^NPR$")


class PaymentResponse(BaseModel):
    transaction_id: str
    sender_id: str
    receiver_id: str
    amount: Decimal
    currency: str
    status: PaymentStatus
    created_at: datetime


payments = {}


@app.get("/")
def root():
    return {
        "message": "National Payment API",
        "version": "1.0.0"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/payments", response_model=PaymentResponse, status_code=201)
def create_payment(payment: PaymentRequest):

    if payment.sender_id == payment.receiver_id:
        raise HTTPException(
            status_code=400,
            detail="Sender and receiver cannot be identical"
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


@app.get("/payments/{transaction_id}")
def get_payment(transaction_id: str):

    payment = payments.get(transaction_id)

    if payment is None:
        raise HTTPException(
            status_code=404,
            detail="Transaction not found"
        )

    return payment
