import asyncio
import logging
from typing import Any

from playwright.async_api import Browser, BrowserContext, Playwright, async_playwright

from app.core.config import settings

logger = logging.getLogger(__name__)

_HEARTBEAT_INTERVAL = 300


class BrowserManager:
    def __init__(self) -> None:
        self._playwright: Playwright | None = None
        self._browser: Browser | None = None
        self._context: BrowserContext | None = None
        self._heartbeat_task: asyncio.Task[None] | None = None
        self._ready = False
        self._start_lock = asyncio.Lock()

    @property
    def is_ready(self) -> bool:
        return self._ready

    async def start(self, storage_state: dict[str, Any] | None = None) -> None:
        async with self._start_lock:
            if self._playwright is not None:
                return

            self._playwright = await async_playwright().start()
            self._browser = await self._playwright.chromium.launch(
                headless=True,
                args=["--no-sandbox", "--disable-setuid-sandbox", "--disable-gpu"],
            )

        kwargs: dict[str, Any] = {
            "viewport": {"width": 1280, "height": 720},
            "user_agent": (
                "Mozilla/5.0 (X11; Linux x86_64; rv:140.0) Gecko/20100101 Firefox/140.0"
            ),
        }
        if storage_state:
            kwargs["storage_state"] = storage_state
            self._ready = True

        self._context = await self._browser.new_context(**kwargs)

    async def get_context(self) -> BrowserContext:
        if self._context is None:
            raise RuntimeError("Browser session not initialized")
        return self._context

    async def get_storage_state(self) -> dict[str, Any]:
        if self._context is None:
            return {}
        return await self._context.storage_state()

    async def get_cookies_dict(self) -> dict[str, str]:
        if self._context is None:
            return {}
        cookies = await self._context.cookies()
        return {c["name"]: c["value"] for c in cookies}

    async def mark_ready(self) -> None:
        self._ready = True

    async def _heartbeat_loop(self) -> None:
        while True:
            try:
                await asyncio.sleep(_HEARTBEAT_INTERVAL)
                if not self._ready or self._context is None:
                    continue
                page = await self._context.new_page()
                await page.goto(settings.kwork_url, wait_until="domcontentloaded")
                await page.evaluate(
                    "window.scrollTo(0, document.body.scrollHeight * 0.3)"
                )
                await asyncio.sleep(1.5)
                await page.evaluate("window.scrollTo(0, 0)")
                await page.close()
                logger.info("Heartbeat: random action on kwork.ru")
            except asyncio.CancelledError:
                break
            except Exception:
                logger.warning("Heartbeat action failed", exc_info=True)

    async def start_heartbeat(self) -> None:
        if self._heartbeat_task is None or self._heartbeat_task.done():
            self._heartbeat_task = asyncio.create_task(self._heartbeat_loop())
            logger.info("Browser heartbeat started")

    async def stop_heartbeat(self) -> None:
        if self._heartbeat_task and not self._heartbeat_task.done():
            self._heartbeat_task.cancel()
            try:
                await self._heartbeat_task
            except asyncio.CancelledError:
                pass
            self._heartbeat_task = None

    async def stop(self) -> None:
        await self.stop_heartbeat()
        if self._context:
            await self._context.close()
        if self._browser:
            await self._browser.close()
        if self._playwright:
            await self._playwright.stop()
        self._context = None
        self._browser = None
        self._playwright = None
        self._ready = False
        logger.info("Browser stopped")


browser_manager = BrowserManager()
