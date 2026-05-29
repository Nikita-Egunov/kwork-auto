from fastapi import APIRouter

from app.api.v1.healthcheck import router as healthcheck_router
from app.api.v1.login import router as login_router

router = APIRouter()
router.include_router(healthcheck_router)
router.include_router(login_router)
