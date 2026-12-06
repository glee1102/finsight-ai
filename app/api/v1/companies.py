from fastapi import APIRouter, HTTPException, Depends
from app.schemas.company import Company
from app.repositories.company_repository import find_all_companies, find_company
from sqlalchemy.orm import Session
from app.core.database import get_db

router = APIRouter()


@router.get("/companies", response_model=list[Company])
def list_companies(session: Session = Depends(get_db)) -> list[Company]:
    return find_all_companies(session)


@router.get("/companies/{corp_code}", response_model=Company)
def get_company(corp_code: str, session: Session = Depends(get_db)) -> Company:
    company = find_company(session, corp_code)
    if company is None:
        raise HTTPException(
            status_code=404,
            detail="Company not found"
        )
    return company


