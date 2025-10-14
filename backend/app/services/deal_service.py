import threading
from datetime import datetime

from fastapi import HTTPException

from app.database import deals_collection
from app.models.deal import BuyerConfirm, Deal, DealCreate
from app.services.discord_service import discord_service


class DealService:
    @staticmethod
    def get_deal(deal_id: str) -> Deal:
        deal = deals_collection.find_one({"deal_id": deal_id})
        if not deal:
            raise HTTPException(status_code=404, detail="Deal not found")
        return deal

    @staticmethod
    def create_deal(deal: DealCreate) -> Deal:
        deal_dict = deal.model_dump()
        result = deals_collection.insert_one(deal_dict)
        deal_dict["_id"] = str(result.inserted_id)
        return Deal(**deal_dict)  # Convert dict back to Deal model

    @staticmethod
    async def confirm_deal(deal_id: str, buyer_data: BuyerConfirm) -> Deal:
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

        # Create Discord channel in background thread
        def create_channel():
            discord_service.handle_deal_confirmation_sync(
                result["seller_discord_id"], result["buyer_discord_id"], deal_id
            )

        if discord_service.client:
            threading.Thread(target=create_channel, daemon=True).start()

        return Deal(**result)
