import os
from dotenv import load_dotenv

load_dotenv()

os.environ["DATABASE_URL"] = os.environ["TEST_DATABASE_URL"]

from collections.abc import Iterator
import pytest
from app.core.database import engine, SessionLocal
from app.models.base import Base
from app.models.company import Company as CompanyModel
from app.models.financial_statement import FinancialStatement as FinancialStatementModel

@pytest.fixture(scope="session", autouse=True)
def setup_database() -> Iterator[None]:
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    with SessionLocal() as session:
       session.add_all([
           CompanyModel(corp_code = "00126380", corp_name = "Samsung Electronics", stock_code = "005930"),
           CompanyModel(corp_code = "00112882", corp_name = "Kyobo")
       ]) 
       session.commit()
       session.add_all([
            FinancialStatementModel(corp_code="00126380", year=2024, revenue=300, net_income=100, total_assets=1000),
            FinancialStatementModel(corp_code="00126380", year=2025, revenue=250, net_income=50, total_assets=1050)
       ])
       session.commit()
    yield
    Base.metadata.drop_all(engine)
    
