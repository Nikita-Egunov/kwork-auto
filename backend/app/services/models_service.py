import logging
import time
from typing import Any

import httpx

logger = logging.getLogger(__name__)

# API endpoints for model listing
_MODELS_ENDPOINTS = {
    "OpenRouter": "https://openrouter.ai/api/v1/models",
    "OpenAI": "https://api.openai.com/v1/models",
    "MistralAi": "https://api.mistral.ai/v1/models",
}

# Simple in-memory cache: {provider: (models_list, fetch_timestamp)}
_CACHE: dict[str, tuple[list[str], float]] = {}
_CACHE_TTL_SECONDS = 300  # 5 minutes


def _extract_model_ids(data: dict[str, Any]) -> list[str]:
    """Extract model IDs from provider API response.

    All supported providers follow the OpenAI-compatible format:
    {"data": [{"id": "model-name", ...}, ...]}
    """
    models = data.get("data") or []
    return [m["id"] for m in models if isinstance(m, dict) and "id" in m]


async def fetch_available_models(
    provider: str,
    api_key: str,
) -> list[str]:
    """Fetch the list of available models from the provider's API.

    Returns a list of model ID strings, or an empty list on failure.
    Results are cached in-memory for 5 minutes to avoid excessive API calls.
    """
    # Check cache
    cache_key = f"{provider}:{api_key[:8]}"
    if cache_key in _CACHE:
        models, timestamp = _CACHE[cache_key]
        if time.time() - timestamp < _CACHE_TTL_SECONDS:
            logger.debug("Returning cached models for %s", provider)
            return models

    endpoint = _MODELS_ENDPOINTS.get(provider)
    if not endpoint:
        logger.warning("No models endpoint configured for provider: %s", provider)
        return []

    headers = {
        "Authorization": f"Bearer {api_key.strip()}",
        "Content-Type": "application/json",
    }

    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                endpoint,
                headers=headers,
                timeout=15.0,
            )
            response.raise_for_status()
            data = response.json()
            models = _extract_model_ids(data)
            _CACHE[cache_key] = (models, time.time())
            logger.info(
                "Fetched %d models from %s", len(models), provider,
            )
            return models
    except httpx.HTTPStatusError as e:
        logger.warning(
            "Failed to fetch models from %s: HTTP %s — %s",
            provider, e.response.status_code, e.response.text[:300],
        )
        return []
    except httpx.RequestError as e:
        logger.warning("Failed to fetch models from %s: %s", provider, e)
        return []
    except Exception:
        logger.exception("Unexpected error fetching models from %s", provider)
        return []
