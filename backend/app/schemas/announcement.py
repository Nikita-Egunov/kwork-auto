from pydantic import BaseModel, Field


class AnnouncementActionRequest(BaseModel):
    id: int
    appruve: bool
    response: str | None = None


class AnnouncementActionResponse(BaseModel):
    message: str = "OK"
