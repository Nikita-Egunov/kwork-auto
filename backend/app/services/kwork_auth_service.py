import asyncio
import json
import logging
from typing import Any

from playwright.async_api import Route

from app.core.config import settings
from app.services.browser_manager import browser_manager

logger = logging.getLogger(__name__)

_LOGIN_BUTTON = "li span.login-js"
_USERNAME_INPUT = "input[placeholder*='Электронная почта или логин']"
_PASSWORD_INPUT = "input[placeholder='Пароль']"
_SUBMIT_BUTTON = "button.kw-button--green"


class KworkLoginError(Exception):
    def __init__(self, message: str, need_2fa: bool = False) -> None:
        self.message = message
        self.need_2fa = need_2fa
        super().__init__(message)


async def login_to_kwork(login: str, password: str) -> dict[str, Any]:
    context = await browser_manager.get_context()
    page = await context.new_page()

    try:
        api_body: dict[str, Any] = {}
        body_read = asyncio.Event()

        async def _handle_route(route: Route) -> None:
            nonlocal api_body
            response = await route.fetch()
            try:
                text = await response.text()
                logger.info(
                    "Login API response: %s body=%s", response.status, text[:300]
                )
                api_body = json.loads(text)
            except Exception as e:
                logger.warning("Failed to read login response: %s", e)
            body_read.set()
            await route.fulfill(response=response)

        await page.goto(settings.kwork_url, wait_until="domcontentloaded")
        await page.wait_for_load_state("networkidle")

        login_btn = page.locator(_LOGIN_BUTTON).first
        if not await login_btn.is_visible():
            cookies = await browser_manager.get_cookies_dict()
            storage_state = await browser_manager.get_storage_state()
            logger.info("Already logged in to Kwork, session reused")
            return {
                "api_response": {"success": True},
                "cookies": cookies,
                "storage_state": storage_state,
            }

        await login_btn.click()
        await page.wait_for_timeout(1000)

        username_input = page.locator(_USERNAME_INPUT).first
        await username_input.wait_for(timeout=10_000)
        await username_input.fill(login)

        password_input = page.locator(_PASSWORD_INPUT).first
        await password_input.fill(password)

        submit_btn = page.locator(_SUBMIT_BUTTON).first
        await page.route("**/api/user/login", _handle_route)
        await submit_btn.click()

        try:
            await asyncio.wait_for(body_read.wait(), timeout=20.0)
        finally:
            await page.unroute("**/api/user/login")

        cookies = await browser_manager.get_cookies_dict()
        storage_state = await browser_manager.get_storage_state()

        if not api_body:
            raise KworkLoginError("No response received from Kwork login API")

        if api_body.get("need_2fa"):
            raise KworkLoginError(
                "Требуется двухфакторная аутентификация. Войдите вручную через браузер.",
                need_2fa=True,
            )

        if not api_body.get("success"):
            error_text = api_body.get("error") or "Unknown login error"
            raise KworkLoginError(error_text)

        return {
            "api_response": api_body,
            "cookies": cookies,
            "storage_state": storage_state,
        }
    except asyncio.TimeoutError:
        raise KworkLoginError("Login API did not respond within 20 seconds")
    except KworkLoginError:
        raise
    except Exception as e:
        logger.exception("Kwork login failed")
        raise KworkLoginError(str(e)) from e
    finally:
        await page.close()
