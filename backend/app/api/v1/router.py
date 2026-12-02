from fastapi import APIRouter

from app.apps.exports.router import router as exports_router
from app.apps.opportunities.router import router as opportunities_router
from app.apps.submissions.router import router as submissions_router

router = APIRouter(prefix="/api/v1")
router.include_router(opportunities_router)
router.include_router(submissions_router)
router.include_router(exports_router)
