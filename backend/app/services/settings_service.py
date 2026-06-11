import logging
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import decrypt_password, encrypt_password
from app.models.settings import (
    PROFILE_DEFAULT,
    SYSTEM_PROMPT_DEFAULT,
    USER_PROMPT_DEFAULT,
    Settings,
)
from app.models.user import User
from app.services.user_service import upsert_user_credentials as _upsert_user_creds
from app.services.models_service import fetch_available_models

logger = logging.getLogger(__name__)

# Hardcoded list of available AI providers (based on supported SDKs/APIs)
AVALIBLE_PROVIDERS = ["OpenAI", "MistralAi", "OpenRouter"]


def _deep_merge(base: dict[str, Any], patch: dict[str, Any]) -> dict[str, Any]:
    """Deep merge patch into base dict. Nested dicts are merged, not replaced."""
    result = dict(base)
    for key, value in patch.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = _deep_merge(result[key], value)
        else:
            result[key] = value
    return result


async def ensure_default_settings(session: AsyncSession) -> Settings:
    """Ensure a Settings row exists with defaults. Called at app startup."""
    result = await session.execute(select(Settings).limit(1))
    existing = result.scalar_one_or_none()
    if existing is not None:
        return existing

    row = Settings(
        text_ai_credentials=None,
        use_ai_to_filter=False,
        filters={"key_words": None, "cost": {"from_": 0, "to_": 0}},
        ai_filters={
            "ai_credentials": {
                "api_key": None,
                "avalible_providers": AVALIBLE_PROVIDERS,
                "provider": None,
                "avalible_models": [],
                "model": None,
            },
            "filter_promt": "Нужно написать дефолтный промт и сюда вставлять",
            "cost": {"from_": 0, "to_": 0},
            "score": 5,
        },
    )
    session.add(row)
    await session.commit()
    logger.info("Created default Settings row at startup")
    return row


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
        text_ai = dict(settings_row.text_ai_credentials)
        # Always override with hardcoded provider list
        text_ai["avalible_providers"] = AVALIBLE_PROVIDERS
        # Fetch available models from provider API (not stored in DB)
        provider = text_ai.get("provider", "")
        api_key = text_ai.get("api_key", "")
        if provider and api_key:
            try:
                models = await fetch_available_models(provider, api_key)
                text_ai["avalible_models"] = models
            except Exception:
                logger.warning("Failed to fetch models, keeping empty list", exc_info=True)
                text_ai["avalible_models"] = []
        else:
            text_ai["avalible_models"] = []
    else:
        # Return structured default instead of null
        text_ai = {
            "api_key": None,
            "avalible_providers": AVALIBLE_PROVIDERS,
            "provider": None,
            "avalible_models": [],
            "model": None,
        }

    filters = None
    if settings_row and settings_row.filters:
        filters = settings_row.filters
    else:
        filters = {
            "key_words": None,
            "cost": {"from_": 0, "to_": 0},
        }


    ai_filters = None
    if settings_row and settings_row.ai_filters:
        ai_filters = settings_row.ai_filters
        # Also fetch available models for ai_filters credentials
        ai_creds = ai_filters.get("ai_credentials") if isinstance(ai_filters, dict) else None
        if ai_creds:
            ai_creds["avalible_providers"] = AVALIBLE_PROVIDERS
            provider = ai_creds.get("provider", "")
            api_key = ai_creds.get("api_key", "")
            if provider and api_key:
                try:
                    models = await fetch_available_models(provider, api_key)
                    ai_creds["avalible_models"] = models
                except Exception:
                    logger.warning("Failed to fetch models for ai_filters, keeping empty list", exc_info=True)
                    ai_creds["avalible_models"] = []
            else:
                ai_creds["avalible_models"] = []
        # Ensure score has a default
        if ai_filters.get("score") is None:
            ai_filters["score"] = 5
    else:
        ai_filters = {
            "ai_credentials": {
                "api_key": None,
                "avalible_providers": AVALIBLE_PROVIDERS,
                "provider": None,
                "avalible_models": [],
                "model": None,
            },
            "filter_promt": "Нужно написать дефолтный промт и сюда вставлять",
            "cost": {"from_": 0, "to_": 0},
            "score": 5,
        }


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


async def update_settings(
    session: AsyncSession,
    *,
    text_ai_credentials: dict[str, Any] | None = None,
    profile: str | None = None,
    system_prompt: str | None = None,
    user_prompt: str | None = None,
    use_ai_to_filter: bool | None = None,
    filters: dict[str, Any] | None = None,
    ai_filters: dict[str, Any] | None = None,
) -> Settings:
    result = await session.execute(select(Settings).limit(1))
    settings_row: Settings | None = result.scalar_one_or_none()

    if settings_row is None:
        settings_row = Settings()
        session.add(settings_row)

    if text_ai_credentials is not None:
        existing = settings_row.text_ai_credentials or {}
        settings_row.text_ai_credentials = _deep_merge(existing, text_ai_credentials)
    if profile is not None:
        settings_row.profile = profile
    if system_prompt is not None:
        settings_row.system_prompt = system_prompt
    if user_prompt is not None:
        settings_row.user_prompt = user_prompt
    if use_ai_to_filter is not None:
        settings_row.use_ai_to_filter = use_ai_to_filter
    if filters is not None:
        existing = settings_row.filters or {}
        settings_row.filters = _deep_merge(existing, filters)
    if ai_filters is not None:
        existing = settings_row.ai_filters or {}
        settings_row.ai_filters = _deep_merge(existing, ai_filters)

    await session.commit()
    return settings_row


async def update_user_credentials(
    session: AsyncSession,
    *,
    login: str | None = None,
    password: str | None = None,
) -> User | None:
    if login is None and password is None:
        return None

    # Full credentials → upsert (creates or updates, handles new user)
    if login is not None and password is not None:
        return await _upsert_user_creds(session, login, password)

    # Partial update → need existing user, update only provided field
    result = await session.execute(select(User).limit(1))
    user = result.scalar_one_or_none()
    if user is None:
        return None

    if login is not None:
        user.login = login
    if password is not None:
        user.password_encrypted = encrypt_password(password)

    await session.commit()
    return user
