from app.schemas.financial_statement import FinancialStatement
from app.core.database import SessionLocal
from app.models.financial_statement import FinancialStatement as FinancialStatementModel
from sqlalchemy import select


def find_financial_statements(corp_code:str, year:int | None = None) -> list[FinancialStatement]: #returns a list of financial statements based on company
    with SessionLocal() as session:
        result = []
        query = select(FinancialStatementModel).where(FinancialStatementModel.corp_code == corp_code)
        if year is not None:
            query = query.where(FinancialStatementModel.year == year)
        query = query.order_by(FinancialStatementModel.year)
        financial_statement_models = session.scalars(query).all()
        for financial_statement_model in financial_statement_models:
            financial_statement = FinancialStatement.model_validate(financial_statement_model, from_attributes=True)
            result.append(financial_statement)
        return result

def find_financial_statement(corp_code: str, year: int) -> FinancialStatement | None: #returns a single financial statement about a company in that year
    with SessionLocal() as session:
        financial_statement_model = session.scalars(select(FinancialStatementModel).where(
            FinancialStatementModel.corp_code == corp_code, 
            FinancialStatementModel.year == year)).first()
        if financial_statement_model is None:
            return None
        financial_statement = FinancialStatement.model_validate(financial_statement_model, from_attributes=True)
        return financial_statement
