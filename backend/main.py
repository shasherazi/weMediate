import os
import uuid
from datetime import datetime
from enum import StrEnum
from typing import Annotated

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, BeforeValidator, Field
from pymongo import MongoClient

load_dotenv()
app = FastAPI()
client = MongoClient(os.getenv("MONGODB_URI"))
db = client.get_database("mediation")
deals_collection = db.get_collection("deals")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # SvelteKit dev server
    allow_methods=["*"],
    allow_headers=["*"],
)

try:
    client.admin.command("ping")
    print("Pinged your deployment. You successfully connected to MongoDB!")
except Exception as e:
    print(e)


class Status(StrEnum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    COMPLETED = "completed"


class DealBase(BaseModel):
    deal_id: str = Field(
        default_factory=lambda: str(uuid.uuid4()),
        description="Unique identifier for the deal",
        examples=["123e4567-e89b-12d3-a456-426614174000"],
    )
    seller_discord_id: str = Field(
        ...,
        description="Discord ID of the seller",
        examples=["shahserazi", ".jamesaran"],
    )
    product: str = Field(
        ...,
        description="Name and description of the product",
        examples=["iPhone 13", "MacBook Pro"],
    )
    price: int = Field(
        ..., description="Price of the product in PKR", examples=[150000, 250000]
    )
    commission: int = Field(
        ..., description="Commission in PKR (1%)", examples=[1500, 2500]
    )
    buyer_discord_id: str | None = Field(
        default=None,
        description="Discord ID of the buyer",
        examples=["johnDoe", "alice123"],
    )
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(),
        description="Timestamp when the deal was created",
        examples=["2023-10-01T12:00:00Z"],
    )
    status: str = Field(
        default="pending",
        description="Status of the deal",
        examples=["pending", "confirmed", "completed"],
    )


class DealCreate(DealBase):
    pass


PyObjectId = Annotated[str, BeforeValidator(str)]


class Deal(DealBase):
    id: PyObjectId = Field(alias="_id", description="Unique identifier for the deal")


class BuyerConfirm(BaseModel):
    buyer_discord_id: str = Field(
        ..., description="Discord ID of the buyer", examples=["johnDoe", "alice123"]
    )


@app.get("/")
def read_root():
    return {"Hello": "World"}


@app.get("/deals/{deal_id}", response_model=Deal)
def get_deal(deal_id: str):
    deal = deals_collection.find_one({"deal_id": deal_id})
    if not deal:
        raise HTTPException(status_code=404, detail="Deal not found")
    return deal


@app.post("/deals/", response_model=Deal)
def create_deal(deal: DealCreate):
    deal_dict = deal.model_dump()
    result = deals_collection.insert_one(deal_dict)
    deal_dict["_id"] = str(result.inserted_id)
    return deal_dict


@app.patch("/deals/{deal_id}/confirm", response_model=Deal)
def confirm_deal(deal_id: str, buyer_data: BuyerConfirm):
    result = deals_collection.find_one_and_update(
        {"deal_id": deal_id, "status": "pending"},
        {
            "$set": {
                "buyer_discord_id": buyer_data.buyer_discord_id,
                "status": "confirmed",
                "confirmed_at": datetime.utcnow(),
            }
        },
        return_document=True,
    )
    if not result:
        raise HTTPException(
            status_code=404, detail="Deal not found or already confirmed"
        )
    return result
