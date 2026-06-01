from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel


class AnnouncementResponse(BaseModel):
    id: int
    title: str
    description: str | None = None
    price: Decimal | None = None
    category: str | None = None
    status: str | None = None
    url: str | None = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class AnnouncementsListResponse(BaseModel):
    announcements: list[AnnouncementResponse]
    total: int

class AnnouncementActionRequest(BaseModel):
    id: int 
    appruve: bool
    response: str | None = None


class AnnouncementActionResponse(BaseModel):
    message: str = "OK"