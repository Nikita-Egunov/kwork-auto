from fastapi import APIRouter

from app.schemas.health import HealthResponse

router = APIRouter()


@router.get("/healthcheck", response_model=HealthResponse)
async def healthcheck() -> HealthResponse:
    return HealthResponse()
