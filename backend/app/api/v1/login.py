from fastapi import APIRouter
from pydantic import BaseModel, Field

router = APIRouter()


class LoginRequest(BaseModel):
    csrf_user_token: str = Field(alias="CSRF_USER_TOKEN")
    kwork_rorssihek: str = Field(alias="KWORK_RORSSQIHEK")


@router.post("/login")
async def login(body: LoginRequest) -> dict[str, str]:
    return {"message": "OK"}
