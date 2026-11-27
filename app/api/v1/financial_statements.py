from fastapi import APIRouter, HTTPException
from app.schemas.financial_statement import FinancialStatement
from app.services.financial_statement_service import get_financial_statements

router = APIRouter()

@router.get("/companies/{corp_code}/financial-statements", response_model=list[FinancialStatement])
def list_financial_statements(corp_code: str) -> list[FinancialStatement]:
    financial_statements = get_financial_statements(corp_code)
    if financial_statements is None:
        raise HTTPException(
            status_code = 404,
            detail = "Company not found"
        )
    return financial_statements

