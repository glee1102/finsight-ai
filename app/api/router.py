from fastapi import APIRouter
from app.api.v1.companies import router as companies_router

router = APIRouter(prefix="/api/v1")
router.include_router(companies_router)