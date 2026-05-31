from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.schemas.announcement import AnnouncementsListResponse
from app.services.announcement_service import get_announcements

router = APIRouter()


@router.get("/announcements", response_model=AnnouncementsListResponse)
async def list_announcements(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    session: AsyncSession = Depends(get_session),
) -> AnnouncementsListResponse:
    announcements, total = await get_announcements(
        session, skip=skip, limit=limit
    )
    return AnnouncementsListResponse(
        announcements=announcements,
        total=total,
    )
