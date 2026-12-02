from fastapi import APIRouter

from app.apps.opportunities.router import router as opportunities_router

router = APIRouter(prefix="/api/v1")
router.include_router(opportunities_router)
