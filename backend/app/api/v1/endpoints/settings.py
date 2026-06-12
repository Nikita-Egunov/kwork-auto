import logging

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import get_current_user
from app.db.session import get_session
from app.schemas.settings import SettingsResponse, SettingsUpdate
from app.services.settings_service import (
    get_settings,
    update_settings,
    update_user_credentials,
)

logger = logging.getLogger(__name__)
router = APIRouter(dependencies=[Depends(get_current_user)])


@router.get("/settings", response_model=SettingsResponse)
async def get_user_settings(
    session: AsyncSession = Depends(get_session),
) -> SettingsResponse:
    data = await get_settings(session)
    return SettingsResponse(**data)


@router.patch("/settings", response_model=SettingsResponse)
async def patch_user_settings(
    body: SettingsUpdate,
    session: AsyncSession = Depends(get_session),
) -> SettingsResponse:
    # Update kwork credentials (User table)
    if body.kwork_credentials is not None:
        creds = body.kwork_credentials
        user_kwargs = {}
        if creds.login is not None:
            user_kwargs["login"] = creds.login
        if creds.password is not None:
            user_kwargs["password"] = creds.password
        if user_kwargs:
            await update_user_credentials(session, **user_kwargs)

    # Update settings fields (Settings table)
    update_kwargs = {}
    if body.text_ai_credentials is not None:
        creds = body.text_ai_credentials.model_dump(exclude_none=True)
        # Strip hardcoded/fetched fields — client cannot change these
        creds.pop("avalible_providers", None)
        creds.pop("avalible_models", None)
        update_kwargs["text_ai_credentials"] = creds
    if body.profile is not None:
        update_kwargs["profile"] = body.profile
    if body.system_prompt is not None:
        update_kwargs["system_prompt"] = body.system_prompt
    if body.user_prompt is not None:
        update_kwargs["user_prompt"] = body.user_prompt
    if body.use_ai_to_filter is not None:
        update_kwargs["use_ai_to_filter"] = body.use_ai_to_filter
    if body.filters is not None:
        update_kwargs["filters"] = body.filters.model_dump(exclude_none=True)
    if body.ai_filters is not None:
        af = body.ai_filters.model_dump(exclude_none=True)
        # Strip hardcoded/fetched fields from nested ai_credentials
        inner = af.get("ai_credentials")
        if isinstance(inner, dict):
            inner.pop("avalible_providers", None)
            inner.pop("avalible_models", None)
        update_kwargs["ai_filters"] = af

    if update_kwargs:
        await update_settings(session, **update_kwargs)

    data = await get_settings(session)
    return SettingsResponse(**data)
