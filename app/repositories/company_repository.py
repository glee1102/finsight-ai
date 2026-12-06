from app.schemas.company import Company
from app.core.database import SessionLocal
from app.models.company import Company as CompanyModel
from sqlalchemy import select

def find_all_companies() -> list[Company]:
    with SessionLocal() as session:
        companies = []
        company_models = session.scalars(select(CompanyModel).order_by(CompanyModel.corp_code)).all()
        for company_model in company_models:
            company = Company.model_validate(company_model, from_attributes=True)
            companies.append(company)
        return companies
        
        

def find_company(corp_code: str) -> Company | None:
    with SessionLocal() as session:
        company_model = session.get(CompanyModel, corp_code)
        if company_model is None:
             return None
        company = Company.model_validate(company_model, from_attributes=True)
        return company


