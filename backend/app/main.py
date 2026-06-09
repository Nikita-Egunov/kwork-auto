import asyncio

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from app.api.v1.endpoints.health import router as health_router
from app.api.v1.endpoints.announcements import router as announcements_router
from app.api.v1.endpoints.login import router as login_router
from app.api.v1.endpoints.settings import router as settings_router
from app.api.v1.endpoints.ai_response import router as ai_response_router
from app.core.config import settings
from app.db.session import async_session, engine
from app.models.base import Base
from app.models.user import User
from app.services.browser_manager import browser_manager
from app.services.settings_service import ensure_default_settings
from app.services.announcement_service import cleanup_expired_announcements_loop
import logging
from fastapi.middleware.cors import CORSMiddleware

logger = logging.getLogger(__name__)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    datefmt="%H:%M:%S",
    force=True,
)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    cleanup_task = asyncio.create_task(
        cleanup_expired_announcements_loop(async_session)
    )

    async with async_session() as session:
        result = await session.execute(select(User).limit(1))
        user = result.scalar_one_or_none()
        # Ensure default settings row exists (with non-null filters/ai_filters)
        await ensure_default_settings(session)

        if user and user.browser_session_data:
            logger.info("Restoring saved browser session on startup")
            try:
                await browser_manager.start(storage_state=user.browser_session_data)
                await browser_manager.mark_ready()
                await browser_manager.start_heartbeat()
                logger.info("Browser session restored successfully")
            except Exception:
                logger.warning(
                    "Failed to restore browser session, re-login required",
                    exc_info=True,
                )

    yield

    cleanup_task.cancel()
    try:
        await cleanup_task
    except asyncio.CancelledError:
        pass
    await browser_manager.stop()
    await engine.dispose()


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    debug=settings.debug,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in settings.cors_origins.split(",")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router, prefix="/api/v1")
app.include_router(login_router, prefix="/api/v1")
app.include_router(announcements_router, prefix="/api/v1")
app.include_router(settings_router, prefix="/api/v1")
app.include_router(ai_response_router, prefix="/api/v1")
