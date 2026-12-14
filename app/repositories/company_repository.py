from sqlalchemy.orm import Session
from app.schemas.company import Company
from app.models.company import Company as CompanyModel
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert

def find_all_companies(session: Session) -> list[Company]:
    companies = []
    company_models = session.scalars(select(CompanyModel).order_by(CompanyModel.corp_code)).all()
    for company_model in company_models:
        company = Company.model_validate(company_model, from_attributes=True)
        companies.append(company)
    return companies
        
        
def find_company(session: Session, corp_code: str) -> Company | None:
    company_model = session.get(CompanyModel, corp_code)
    if company_model is None:
        return None
    company = Company.model_validate(company_model, from_attributes=True)
    return company

def upsert_companies(session: Session, companies: list[Company]) -> None:
    if not companies:
        return 
    list_dicts = []
    for company in companies:
        company_dict = company.model_dump()
        list_dicts.append(company_dict)
    statement = insert(CompanyModel).values(list_dicts)
    upsert = statement.on_conflict_do_update(
        index_elements=["corp_code"],
        set_= {
            "corp_name": statement.excluded.corp_name,
            "stock_code": statement.excluded.stock_code
        }
    )
    session.execute(upsert)
