from app.schemas.financial_statement import FinancialStatement
from app.models.financial_statement import FinancialStatement as FinancialStatementModel
from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.dialects.postgresql import insert

def find_financial_statements(session: Session, corp_code:str, year:int | None = None) -> list[FinancialStatement]: #returns a list of financial statements based on company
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

def find_financial_statement(session: Session, corp_code: str, year: int) -> FinancialStatement | None: #returns a single financial statement about a company in that year
    financial_statement_model = session.scalars(select(FinancialStatementModel).where(
        FinancialStatementModel.corp_code == corp_code, 
        FinancialStatementModel.year == year)).first()
    if financial_statement_model is None:
        return None
    financial_statement = FinancialStatement.model_validate(financial_statement_model, from_attributes=True)
    return financial_statement

def upsert_financial_statement(session: Session, financial_statement: FinancialStatement) -> None:
    pydantic_dict = financial_statement.model_dump()
    statement = insert(FinancialStatementModel).values(pydantic_dict)
    upsert = statement.on_conflict_do_update(
        index_elements=["corp_code", "year"],
        set_= {
            "revenue": statement.excluded.revenue,
            "net_income": statement.excluded.net_income,
            "total_assets": statement.excluded.total_assets
        }
    ) 
    session.execute(upsert)
 

