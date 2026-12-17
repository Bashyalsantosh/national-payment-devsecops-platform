from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from app.models.payment import PaymentStatus


class PaymentRequest(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )

    sender_id: str = Field(
        min_length=3,
        max_length=50
    )
    receiver_id: str = Field(
        min_length=3,
        max_length=50
    )
    amount: Decimal = Field(
        gt=0,
        max_digits=12,
        decimal_places=2
    )
    currency: str = Field(
        default="NPR",
        pattern=r"^NPR$"
    )


class PaymentResponse(BaseModel):
    transaction_id: str
    sender_id: str
    receiver_id: str
    amount: Decimal
    currency: str
    status: PaymentStatus
    created_at: datetime
