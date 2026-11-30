from app.schemas.financial_statement import FinancialStatement
from app.repositories.company_repository import find_company
from app.repositories.financial_statement_repository import find_financial_statements,find_financial_statement
from app.core.exceptions import CompanyNotFoundError, FinancialStatementNotFoundError


def get_financial_statements(corp_code: str, year: int | None = None) -> list[FinancialStatement]: #returns financial statements only if the company exists
    company = find_company(corp_code)
    if company is None:
        raise CompanyNotFoundError()
    financial_statements = find_financial_statements(corp_code, year)
    return financial_statements



def get_financial_statement(corp_code:str, year: int) -> FinancialStatement: #returns the financial statement for a company and year
    company = find_company(corp_code)
    if company is None:
        raise CompanyNotFoundError()
    financial_statement = find_financial_statement(corp_code, year)
    if financial_statement is None:
        raise FinancialStatementNotFoundError()
    return financial_statement

