import secrets

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.models.user import User

security = HTTPBearer(auto_error=False)


def generate_auth_token() -> str:
    """Generate a random hex token for authentication."""
    return secrets.token_hex(32)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
    session: AsyncSession = Depends(get_session),
) -> User:
    """FastAPI dependency: validates Bearer token and returns the authenticated User.

    Raises 401 if token is missing, invalid, or doesn't match any user.
    """
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authorization header is required. Please login first.",
        )

    token = credentials.credentials
    result = await session.execute(
        select(User).where(User.auth_token == token)
    )
    user = result.scalar_one_or_none()

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token. Please login again.",
        )

    return user
