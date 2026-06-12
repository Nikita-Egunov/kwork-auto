import logging
import re
from typing import Any

import httpx

logger = logging.getLogger(__name__)

# API endpoints for each supported provider (all use OpenAI-compatible format)
_PROVIDER_URLS: dict[str, str] = {
    "OpenRouter": "https://openrouter.ai/api/v1/chat/completions",
    "OpenAI": "https://api.openai.com/v1/chat/completions",
    "MistralAi": "https://api.mistral.ai/v1/chat/completions",
}

# Словарь замены английских технических терминов на русские аналоги
_RU_REPLACEMENTS = {
    r'\bAPI\b': 'программный интерфейс',
    r'\bJSON\b': 'формат данных',
    r'\bREST\b': 'веб-интерфейс',
    r'\bCRM\b': 'система управления клиентами',
    r'\bDocker\b': 'контейнеризация',
    r'\bbackend\b': 'серверная часть',
    r'\bfrontend\b': 'пользовательский интерфейс',
    r'\bTelegram\b': 'Телеграм',
    r'\bPython\b': 'Питон',
    r'\bSQLite\b': 'база данных',
    r'\bPostgreSQL\b': 'база данных',
    r'\bMySQL\b': 'база данных',
    r'\bRedis\b': 'хранилище данных',
    r'\bgit\b': 'система контроля версий',
    r'\bGitHub\b': 'репозиторий',
    r'\bFastAPI\b': 'веб-фреймворк',
    r'\bFlask\b': 'веб-фреймворк',
    r'\bDjango\b': 'веб-фреймворк',
    r'\bBitrix24\b': 'Битрикс24',
    r'\bNGINX\b': 'веб-сервер',
    r'\bnginx\b': 'веб-сервер',
    r'\bRabbitMQ\b': 'очередь сообщений',
    r'\bHTML\b': 'разметка',
    r'\bCSS\b': 'стили',
    r'\bJavaScript\b': 'Джаваскрипт',
    r'\bTypeScript\b': 'Тайпскрипт',
    r'\bReact\b': 'библиотека',
    r'\b[Bb]ot\b': 'бот',
    r'\bDevOps\b': 'администрирование',
    r'\bNode\.?[Jj]s\b': 'Нод',
    r'\bExcel\b': 'таблицы',
    r'\bFull[- ]?[Ss]tack\b': 'полный цикл',
    r'\bUI\b': 'интерфейс пользователя',
    r'\bengine\b': 'движок',
}

_RU_REPLACEMENTS_RE = [
    (re.compile(pattern), replacement)
    for pattern, replacement in _RU_REPLACEMENTS.items()
]


def _russianize_text(text: str) -> str:
    """Replace English tech terms in generated text with Russian equivalents."""
    for pattern, replacement in _RU_REPLACEMENTS_RE:
        text = pattern.sub(replacement, text)
    # Fix common double-replacement artifacts
    text = text.replace('серверная часть часть', 'серверная часть')
    text = text.replace('пользовательский интерфейс интерфейс', 'пользовательский интерфейс')
    text = text.replace('база данных база данных', 'база данных')
    text = text.replace('библиотека библиотека', 'библиотека')
    # Strip greeting phrases
    text = re.sub(
        r'^(?:Примите мо[её]|Доброе утро|Добрый день|Здравствуйте|Привет)\s*',
        '', text, flags=re.IGNORECASE | re.MULTILINE,
    )
    return text


def _get_provider_order(provider: str, avalible_providers: list[str]) -> list[str]:
    """Build provider order list: main provider first, then all available providers."""
    order = [provider]
    for p in avalible_providers:
        if p != provider and p not in order:
            order.append(p)
    return order


def _safe_format(template: str, **kwargs: str) -> str:
    """
    Safely format a template string, leaving unknown placeholders intact.
    Uses str.replace for known placeholders instead of .format() which raises KeyError.
    """
    result = template
    for key, value in kwargs.items():
        result = result.replace("{" + key + "}", value)
    return result


async def _call_ai_api(
    api_key: str,
    model: str,
    system_prompt: str,
    user_prompt: str,
    provider: str,
    provider_order: list[str] | None = None,
) -> str | None:
    """Call the selected provider's AI API and return the generated text.

    Routes to the correct API endpoint based on the provider parameter.
    All supported providers (OpenAI, MistralAI, OpenRouter) use the same
    OpenAI-compatible request/response format.
    """
    base_url = _PROVIDER_URLS.get(provider)
    if not base_url:
        logger.error("Unknown AI provider: %s", provider)
        return None

    payload: dict[str, Any] = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }

    # OpenRouter-specific: provider routing for fallback chain
    if provider == "OpenRouter" and provider_order:
        payload["provider"] = {
            "order": provider_order,
            "allow_fallbacks": True,
        }

    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                url=base_url,
                headers={
                    "Authorization": f"Bearer {api_key.strip()}",
                    "Content-Type": "application/json",
                },
                json=payload,
                timeout=60.0,
            )

            if response.status_code == 422:
                logger.warning(
                    "AI API returned 422 for model=%s: %s",
                    model, response.text[:500],
                )
                return None

            response.raise_for_status()
            data = response.json()
            raw_text = data["choices"][0]["message"]["content"]
            # Post-process: replace English tech terms with Russian equivalents
            return _russianize_text(raw_text)

    except httpx.HTTPStatusError as e:
        logger.warning(
            "AI API HTTP error for model=%s: status=%s, body=%s",
            model, e.response.status_code, e.response.text[:500],
        )
        return None
    except httpx.RequestError as e:
        logger.warning(
            "AI API request error for model=%s: %s",
            model, str(e),
        )
        return None
    except Exception as e:
        logger.exception("Unexpected AI API error for model=%s: %s", model, str(e))
        return None


async def generate_ai_response(
    project_title: str,
    project_description: str,
    profile_text: str,
    system_prompt: str,
    user_prompt_template: str,
    api_key: str,
    provider: str,
    avalible_providers: list[str],
    model: str,
    avalible_models: list[str],
) -> str | None:
    """
    Generate an AI offer response with model fallback logic.

    - Formats the user_prompt template with actual values (safe replace)
    - Calls the OpenRouter API with the main model
    - If error or 422, tries alternative models from avalible_models
    - Post-processes output: replaces English tech terms with Russian equivalents
    """
    if not api_key:
        logger.error("API key not configured")
        return None

    # Safely format user prompt with actual values
    formatted_user_prompt = _safe_format(
        user_prompt_template,
        project_title=project_title,
        project_description=project_description,
        profile_text=profile_text,
    )

    # Build provider order for OpenRouter routing
    provider_order = _get_provider_order(provider, avalible_providers)

    # Build model list: main model first, then alternatives
    models_to_try = [model]
    for alt_model in avalible_models:
        if alt_model != model:
            models_to_try.append(alt_model)

    last_error = None
    for attempt_model in models_to_try:
        logger.info(
            "Trying AI generation with model=%s, provider=%s",
            attempt_model, provider,
        )

        result = await _call_ai_api(
            api_key=api_key,
            model=attempt_model,
            system_prompt=system_prompt,
            user_prompt=formatted_user_prompt,
            provider=provider,
            provider_order=provider_order,
        )

        if result is not None:
            logger.info(
                "AI generation successful with model=%s", attempt_model,
            )
            return result

        logger.warning(
            "AI generation failed with model=%s, trying next model...", attempt_model,
        )
        last_error = f"All models failed, last tried: {attempt_model}"

    logger.error("All AI models failed: %s", last_error)
    return None


async def score_project_relevance(
    project_title: str,
    project_description: str,
    profile_text: str,
    filter_promt: str,
    api_key: str,
    provider: str,
    avalible_providers: list[str],
    model: str,
) -> int:
    """
    Ask AI to rate how relevant a project is for the developer on a scale of 0-10.

    Sends profile, project details, and filter criteria to the AI.
    Returns an integer 0-10, or 0 on any error.
    """
    if not api_key or not model:
        logger.warning("AI scoring skipped: missing api_key or model")
        return 0

    system_prompt = (
        "Ты — система оценки релевантности проектов. "
        "Оцени, насколько проект подходит разработчику, исходя из его профиля и критериев фильтрации. "
        "Верни ТОЛЬКО одну цифру от 0 до 10, где 0 — совсем не подходит, 10 — идеально подходит. "
        "Ничего не пиши кроме цифры."
    )

    user_prompt = (
        f"Профиль разработчика:\n{profile_text}\n\n"
        f"Название проекта: {project_title}\n\n"
        f"Описание проекта:\n{project_description}\n\n"
        f"Критерии фильтрации:\n{filter_promt}\n\n"
        "Оцени релевантность проекта от 0 до 10 одной цифрой:"
    )

    provider_order = _get_provider_order(provider, avalible_providers)

    try:
        result = await _call_ai_api(
            api_key=api_key,
            model=model,
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            provider=provider,
            provider_order=provider_order,
        )

        if result is None:
            logger.warning("AI scoring returned None for project '%s'", project_title)
            return 0

        # Extract the first number from the response (0-10)
        match = re.search(r'\b(10|[0-9])\b', result.strip())
        if match:
            score = int(match.group(1))
            score = max(0, min(10, score))
            logger.info("AI scored project '%s': %d/10", project_title, score)
            return score

        logger.warning("Could not parse score from AI response: '%s'", result[:200])
        return 0

    except Exception:
        logger.exception("AI scoring failed for project '%s'", project_title)
        return 0
