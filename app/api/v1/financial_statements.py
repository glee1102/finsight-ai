from fastapi import APIRouter, HTTPException, Depends
from app.schemas.financial_statement import FinancialStatement
from app.services import financial_statement_service
from app.core.exceptions import CompanyNotFoundError, FinancialStatementNotFoundError
from sqlalchemy.orm import Session
from app.core.database import get_db

router = APIRouter()

@router.get("/companies/{corp_code}/financial-statements", response_model=list[FinancialStatement])
def list_financial_statements(corp_code: str, year: int | None = None, session: Session = Depends(get_db)) -> list[FinancialStatement]:
    try: 
        financial_statements = financial_statement_service.get_financial_statements(session, corp_code, year)
    except CompanyNotFoundError:
        raise HTTPException(
            status_code = 404,
            detail = "Company not found"
        )
    return financial_statements


@router.get("/companies/{corp_code}/financial-statements/{year}", response_model=FinancialStatement)
def get_financial_statement(corp_code:str, year: int, session: Session = Depends(get_db)) -> FinancialStatement:
    try: 
        financial_statement = financial_statement_service.get_financial_statement(session, corp_code, year)
    except CompanyNotFoundError:
        raise HTTPException(
            status_code = 404,
            detail = "Company not found"
        )
    except FinancialStatementNotFoundError:
        raise HTTPException(
            status_code = 404,
            detail = "Financial Statement not found"
        )
    return financial_statement

