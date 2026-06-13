import logging

from fastapi import APIRouter, Depends, Path
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import get_current_user
from app.db.session import get_session
from app.models.announcement import Announcement
from app.schemas.announcement import (
    AnnouncementActionRequest,
    AnnouncementActionResponse,
    AnnouncementItem,
    AnnouncementsListResponse,
)
from app.services.announcement_service import send_offer_action, fetch_and_get_announcements

logger = logging.getLogger(__name__)
router = APIRouter(dependencies=[Depends(get_current_user)])


@router.get("/announcements/{page}", response_model=AnnouncementsListResponse)
async def list_announcements(
    page: int = Path(..., ge=1, description="Page number (1-based)"),
    session: AsyncSession = Depends(get_session),
) -> AnnouncementsListResponse:
    announcements, total, responses_count, disable_refresh = await fetch_and_get_announcements(
        session, page=page, per_page=10,
    )
    return AnnouncementsListResponse(
        message="OK",
        responses=responses_count,
        disableRefresh=disable_refresh,
        announcements=[AnnouncementItem.from_db(a) for a in announcements],
    )


@router.post("/announcements/action", response_model=AnnouncementActionResponse)
async def announcements_action(
    body: AnnouncementActionRequest,
    session: AsyncSession = Depends(get_session),
) -> AnnouncementActionResponse:
    announcement = await session.get(Announcement, body.id)
    if not announcement:
        return AnnouncementActionResponse(message=f"Announcement with id {body.id} not found")

    if not body.approve:
        logger.info("User declined offer for announcement %s, updating status to reject", body.id)
        announcement.status = "reject"
        await session.commit()
        return AnnouncementActionResponse(message="OK")

    if not body.response:
        return AnnouncementActionResponse(message="response is required when approve is true")

    success, error = await send_offer_action(session, body.id, body.response, body.price)
    if not success:
        return AnnouncementActionResponse(message=error)

    announcement.response = body.response
    announcement.status = "approve"
    await session.commit()
    logger.info("Offer sent for announcement %s, updating status to approve", body.id)
    return AnnouncementActionResponse(message="OK")
