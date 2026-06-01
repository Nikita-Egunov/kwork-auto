from typing import Any

from pydantic import BaseModel


class LoginRequest(BaseModel):
    login: str
    password: str


class LoginResponse(BaseModel):
    message: str = "OK"
    success: bool = True
    token: str | None = None
    need_2fa: bool | None = None
    error: str | None = None
