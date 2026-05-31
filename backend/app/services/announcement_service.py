from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.announcement import Announcement


async def get_announcements(
    session: AsyncSession,
    *,
    skip: int = 0,
    limit: int = 100,
) -> tuple[list[Announcement], int]:
    count_query = select(func.count(Announcement.id))
    total_result = await session.execute(count_query)
    total = total_result.scalar_one()

    query = (
        select(Announcement)
        .order_by(Announcement.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    result = await session.execute(query)
    announcements = list(result.scalars().all())

    return announcements, total
