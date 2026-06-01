import logging

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import generate_auth_token
from app.db.session import get_session
from app.models.user import User
from app.schemas.login import LoginRequest, LoginResponse
from app.services.browser_manager import browser_manager
from app.services.kwork_auth_service import KworkLoginError, login_to_kwork
from app.services.user_service import save_login_session, upsert_user_credentials

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/login", response_model=LoginResponse)
async def login(
    body: LoginRequest,
    session: AsyncSession = Depends(get_session),
) -> LoginResponse:
    try:
        await browser_manager.start()
    except RuntimeError:
        return LoginResponse(
            message="Browser failed to start", success=False, error="Browser failed to start"
        )

    try:
        context = await browser_manager.get_context()
    except RuntimeError:
        return LoginResponse(
            message="Browser session not available", success=False, error="Browser session not available"
        )

    try:
        result = await login_to_kwork(body.login, body.password)
    except KworkLoginError as e:
        return LoginResponse(
            message=e.message,
            success=False,
            need_2fa=e.need_2fa or None,
            error=e.message,
        )
    except Exception:
        logger.exception("Unexpected login error")
        return LoginResponse(
            message="Internal server error",
            success=False,
            error="Internal server error",
        )

    cookies = result["cookies"]
    storage_state = result["storage_state"]

    csrf_token = cookies.get("csrf_user_token")
    rorssiqhek = cookies.get("RORSSQIHEK")
    if not csrf_token and storage_state:
        all_cookies = storage_state.get("cookies", [])
        for c in all_cookies:
            if c["name"] == "csrf_user_token":
                csrf_token = c["value"]
            elif c["name"] == "RORSSQIHEK":
                rorssiqhek = c["value"]

    await upsert_user_credentials(session, body.login, body.password)
    await save_login_session(
        session,
        csrf_user_token=csrf_token,
        rorssiqhek=rorssiqhek,
        browser_session_data=storage_state,
    )

    # Generate auth token for API access
    token = None
    result = await session.execute(select(User).limit(1))
    user = result.scalar_one_or_none()
    if user:
        token = generate_auth_token()
        user.auth_token = token
        await session.commit()

    await browser_manager.mark_ready()
    await browser_manager.start_heartbeat()

    return LoginResponse(token=token)
