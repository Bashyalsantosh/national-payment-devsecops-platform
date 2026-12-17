from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field

from app.models.payment import PaymentStatus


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
