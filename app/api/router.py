from fastapi import APIRouter
from app.api.v1.companies import router as companies_router
from app.api.v1.financial_statements import router as financial_statements_router

router = APIRouter(prefix="/api/v1")
router.include_router(companies_router)
router.include_router(financial_statements_router)
