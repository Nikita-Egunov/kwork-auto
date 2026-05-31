import logging

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.models.announcement import Announcement
from app.schemas.announcement import (
    AnnouncementActionRequest,
    AnnouncementActionResponse,
)
from app.services.announcement_service import send_offer_action

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/announcements/action", response_model=AnnouncementActionResponse)
async def announcements_action(
    body: AnnouncementActionRequest,
    session: AsyncSession = Depends(get_session),
) -> AnnouncementActionResponse:
    if not body.appruve:
        # Пользователь отклонил — просто выходим
        logger.info("User declined offer for announcement %s", body.id)
        return AnnouncementActionResponse(message="OK")

    if not body.response:
        return AnnouncementActionResponse(
            message="response is required when appruve is true"
        )

    # Находим объявление
    announcement = await session.get(Announcement, body.id)
    if not announcement:
        return AnnouncementActionResponse(
            message=f"Announcement with id {body.id} not found"
        )

    # Отправляем отклик на Kwork
    success, error = await send_offer_action(session, body.id, body.response)

    if not success:
        return AnnouncementActionResponse(message=error)

    # Сохраняем отправленный отклик в БД
    announcement.response = body.response
    await session.commit()

    logger.info("Offer sent for announcement %s", body.id)
    return AnnouncementActionResponse(message="OK")
