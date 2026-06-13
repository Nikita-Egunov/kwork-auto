from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field


class AnnouncementItem(BaseModel):
    id: int
    cost: dict[str, int] = {"min": 0, "max": 0}
    title: str
    text: str = ""
    response: str = ""

    model_config = {"from_attributes": True}

    @classmethod
    def from_db(cls, obj) -> "AnnouncementItem":
        # For database objects, we need to handle the price field which is now a dict
        # Extract min and max from the stored JSON object
        price_obj = obj.price if obj.price else {"min": 0, "max": 0}
        return cls(
            id=obj.id,
            cost=price_obj,
            title=obj.title,
            text=obj.description or "",
            response=obj.response or "",
        )


class AnnouncementsListResponse(BaseModel):
    message: str = "OK"
    responses: int = 0
    disableRefresh: bool = False
    announcements: list[AnnouncementItem] = []


class AnnouncementActionRequest(BaseModel):
    id: int
    approve: bool
    response: str | None = None
    price: int | None = None


class AnnouncementActionResponse(BaseModel):
    message: str = "OK"
