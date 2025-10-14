import uuid
from datetime import datetime
from enum import StrEnum
from typing import Annotated

from pydantic import BaseModel, BeforeValidator, Field


class Status(StrEnum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    COMPLETED = "completed"


class DealBase(BaseModel):
    deal_id: str = Field(
        default_factory=lambda: str(uuid.uuid4()),
        description="Unique identifier for the deal",
    )
    seller_discord_id: str = Field(...)
    product: str = Field(...)
    price: int = Field(...)
    commission: int = Field(...)
    buyer_discord_id: str | None = Field(default=None)
    created_at: datetime = Field(default_factory=datetime.now)
    status: str = Field(default="pending")


class DealCreate(DealBase):
    pass


PyObjectId = Annotated[str, BeforeValidator(str)]


class Deal(DealBase):
    id: PyObjectId = Field(alias="_id")


class BuyerConfirm(BaseModel):
    buyer_discord_id: str = Field(...)
