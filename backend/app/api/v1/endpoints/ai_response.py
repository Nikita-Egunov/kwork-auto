import logging

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import get_current_user
from app.db.session import get_session
from app.models.announcement import Announcement
from app.models.settings import (
    PROFILE_DEFAULT,
    SYSTEM_PROMPT_DEFAULT,
    USER_PROMPT_DEFAULT,
    Settings,
)
from app.schemas.ai_response import AiResponseData
from app.services.ai_response_service import generate_ai_response

logger = logging.getLogger(__name__)
router = APIRouter(dependencies=[Depends(get_current_user)])


@router.get("/ai/response", response_model=AiResponseData)
async def get_ai_response(
    id: int = Query(..., description="ID объявления для перегенерации отклика"),
    session: AsyncSession = Depends(get_session),
) -> AiResponseData:
    # 1. Проверяем, существует ли объявление с таким id
    result = await session.execute(
        select(Announcement).where(Announcement.id == id)
    )
    announcement = result.scalar_one_or_none()

    if announcement is None:
        raise HTTPException(
            status_code=404,
            detail=f"Объявление с id={id} не найдено",
        )

    # Проверяем, что у объявления есть title и description
    if not announcement.title or not announcement.description:
        raise HTTPException(
            status_code=400,
            detail=f"У объявления id={id} отсутствуют title или description",
        )

    # 2. Читаем настройки из БД
    settings_result = await session.execute(select(Settings).limit(1))
    settings_row = settings_result.scalar_one_or_none()

    # Валидация: настройки должны существовать
    if settings_row is None:
        raise HTTPException(
            status_code=400,
            detail="Настройки не найдены в БД. Сначала настройте AI через PATCH /settings",
        )

    # Валидация: text_ai_credentials должны быть заполнены
    text_ai = settings_row.text_ai_credentials
    if not text_ai:
        raise HTTPException(
            status_code=400,
            detail="textAiCredentials не настроены. Заполните apiKey, provider, model в настройках",
        )

    api_key = text_ai.get("api_key")
    provider = text_ai.get("provider")
    model = text_ai.get("model")
    avalible_providers = text_ai.get("avalible_providers", [])
    avalible_models = text_ai.get("avalible_models", [])

    if not api_key:
        raise HTTPException(
            status_code=400,
            detail="apiKey не заполнен в textAiCredentials",
        )
    if not provider:
        raise HTTPException(
            status_code=400,
            detail="provider не указан в textAiCredentials",
        )
    if not model:
        raise HTTPException(
            status_code=400,
            detail="model не указана в textAiCredentials",
        )

    # 3. Читаем system_prompt, user_prompt, profile с fallback на дефолты
    system_prompt = (
        settings_row.system_prompt
        if settings_row.system_prompt
        else SYSTEM_PROMPT_DEFAULT
    )
    user_prompt = (
        settings_row.user_prompt
        if settings_row.user_prompt
        else USER_PROMPT_DEFAULT
    )
    profile_text = (
        settings_row.profile
        if settings_row.profile
        else PROFILE_DEFAULT
    )

    # 4. Генерируем текст
    ai_text = await generate_ai_response(
        project_title=announcement.title,
        project_description=announcement.description,
        profile_text=profile_text,
        system_prompt=system_prompt,
        user_prompt_template=user_prompt,
        api_key=api_key,
        provider=provider,
        avalible_providers=avalible_providers,
        model=model,
        avalible_models=avalible_models,
    )

    if ai_text is None:
        raise HTTPException(
            status_code=502,
            detail="Не удалось сгенерировать отклик. Все модели AI вернули ошибку.",
        )

    # 5. Сохраняем сгенерированный текст в БД для этого объявления
    announcement.response = ai_text
    await session.commit()

    return AiResponseData(ai_response=ai_text)
