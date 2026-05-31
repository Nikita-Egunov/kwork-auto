from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import decrypt_password, encrypt_password
from app.models.user import User


async def get_user(session: AsyncSession) -> User | None:
    result = await session.execute(select(User).limit(1))
    return result.scalar_one_or_none()


async def upsert_user_credentials(
    session: AsyncSession, login: str, password: str
) -> User:
    user = await get_user(session)

    if user:
        user.login = login
        user.password_encrypted = encrypt_password(password)
    else:
        user = User(
            login=login,
            password_encrypted=encrypt_password(password),
        )
        session.add(user)

    await session.commit()
    return user


async def save_login_session(
    session: AsyncSession,
    *,
    csrf_user_token: str | None = None,
    rorssiqhek: str | None = None,
    browser_session_data: dict[str, Any] | None = None,
) -> User | None:
    user = await get_user(session)
    if user is None:
        return None

    if csrf_user_token is not None:
        user.csrf_user_token = csrf_user_token
    if rorssiqhek is not None:
        user.rorssiqhek = rorssiqhek
    if browser_session_data is not None:
        user.browser_session_data = browser_session_data

    await session.commit()
    return user
