from fastapi import APIRouter, HTTPException
from app.schemas.company import Company
from app.repositories.company_repository import get_all_companies
from app.repositories.company_repository import find_company

router = APIRouter()
@router.get("/companies", response_model=list[Company])
def list_companies():
    return get_all_companies()

@router.get("/companies/{corp_code}", response_model=Company)
def get_company(corp_code: str):
    company = find_company(corp_code)
    if company is None:
        raise HTTPException(
            status_code=404,
            detail="Company not found"
        )
    return company