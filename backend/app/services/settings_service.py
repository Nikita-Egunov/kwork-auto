from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import decrypt_password
from app.models.settings import (
    PROFILE_DEFAULT,
    SYSTEM_PROMPT_DEFAULT,
    USER_PROMPT_DEFAULT,
    Settings,
)
from app.models.user import User


async def get_settings(
    session: AsyncSession,
) -> dict[str, Any]:
    result = await session.execute(select(Settings).limit(1))
    settings_row: Settings | None = result.scalar_one_or_none()

    result = await session.execute(select(User).limit(1))
    user: User | None = result.scalar_one_or_none()

    kwork_creds = None
    if user and user.password_encrypted:
        kwork_creds = {
            "login": user.login,
            "password": decrypt_password(user.password_encrypted),
        }

    text_ai = None
    if settings_row and settings_row.text_ai_credentials:
        text_ai = settings_row.text_ai_credentials

    filters = None
    if settings_row and settings_row.filters:
        filters = settings_row.filters

    ai_filters = None
    if settings_row and settings_row.ai_filters:
        ai_filters = settings_row.ai_filters

    return {
        "kwork_credentials": kwork_creds,
        "text_ai_credentials": text_ai,
        "profile": settings_row.profile if settings_row and settings_row.profile else PROFILE_DEFAULT,
        "system_prompt": settings_row.system_prompt if settings_row and settings_row.system_prompt else SYSTEM_PROMPT_DEFAULT,
        "user_prompt": settings_row.user_prompt if settings_row and settings_row.user_prompt else USER_PROMPT_DEFAULT,
        "use_ai_to_filter": settings_row.use_ai_to_filter if settings_row else False,
        "filters": filters,
        "ai_filters": ai_filters,
    }
