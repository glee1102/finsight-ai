from fastapi import APIRouter
from app.schemas.company import Company
from app.repositories.company_repository import get_companies

router = APIRouter()
@router.get("/companies", response_model=list[Company])
def list_companies():
    return get_companies()
