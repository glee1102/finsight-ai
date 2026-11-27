from app.schemas.financial_statement import FinancialStatement
from app.repositories.company_repository import find_company
from app.repositories.financial_statement_repository import find_financial_statements


def get_financial_statements(corp_code: str) -> list[FinancialStatement] | None:
    company = find_company(corp_code)
    if company is None:
        return None
    financial_statements = find_financial_statements(corp_code)
    return financial_statements
