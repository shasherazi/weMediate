from fastapi import APIRouter

from app.models.deal import BuyerConfirm, Deal, DealCreate
from app.services.deal_service import DealService

router = APIRouter(prefix="/deals", tags=["deals"])


@router.get("/{deal_id}", response_model=Deal)
def get_deal(deal_id: str):
    return DealService.get_deal(deal_id)


@router.post("/", response_model=Deal)
def create_deal(deal: DealCreate):
    return DealService.create_deal(deal)


@router.patch("/{deal_id}/confirm", response_model=Deal)
async def confirm_deal(deal_id: str, buyer_data: BuyerConfirm):
    return await DealService.confirm_deal(deal_id, buyer_data)
