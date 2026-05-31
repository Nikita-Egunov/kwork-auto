from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.schemas.settings import SettingsResponse
from app.services.settings_service import get_settings

router = APIRouter()


@router.get("/settings", response_model=SettingsResponse)
async def get_user_settings(
    session: AsyncSession = Depends(get_session),
) -> SettingsResponse:
    data = await get_settings(session)
    return SettingsResponse(**data)
