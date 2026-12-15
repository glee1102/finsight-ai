from app.schemas.financial_statement import FinancialStatement
from app.schemas.company import Company
from app.core.exceptions import OpenDartError
import pytest
from collections.abc import Iterator
from sqlalchemy import delete
from app.core.database import SessionLocal
from app.models.financial_statement import FinancialStatement as FinancialStatementModel
from app.models.company import Company as CompanyModel
from app.clients import opendart_client
from app.services import opendart_service
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def fake_fetch_financial_statement(corp_code: str, bsns_year: int, reprt_code: str = "11011", fs_div: str = "CFS") -> FinancialStatement | None:
    if corp_code == "00126380" and bsns_year == 2022:
        raise OpenDartError("Error")
    if corp_code == "00126380" and bsns_year == 2023:
        return FinancialStatement(corp_code="00126380", year=2023, revenue = 500, net_income = 200, total_assets = 1500)
    else:
        return None

@pytest.fixture() 
def clean_up_row() -> Iterator[None]:
    yield
    with SessionLocal() as session:
        session.execute(delete(FinancialStatementModel).where(
            FinancialStatementModel.corp_code == "00126380", FinancialStatementModel.year == 2023
            )
        )
        session.commit()

def test_ingest_financial_statements(monkeypatch: pytest.MonkeyPatch, clean_up_row: None) -> None:
    monkeypatch.setattr(opendart_client, "fetch_financial_statement", fake_fetch_financial_statement)
    with SessionLocal() as session:
        summary = opendart_service.ingest_financial_statements(session, [2022, 2023])
        assert summary == opendart_service.IngestionSummary(attempted=4, loaded=1, skipped=2, failed=1)
        response = client.get("/api/v1/companies/00126380/financial-statements/2023")
        assert response.status_code == 200
        assert response.json() == {
            "corp_code": "00126380", 
            "year": 2023,
            "revenue": 500,
            "net_income": 200,
            "total_assets": 1500
        }
        
def fake_fetch_companies() -> list[Company]:
    fake_list = []
    a = Company(corp_code="11111111", corp_name="FakeCompanyA", stock_code="111111")
    b = Company(corp_code="22222222", corp_name="FakeCompanyB", stock_code="222222")
    c = Company(corp_code="33333333", corp_name="FakeCompanyC")
    fake_list.extend([a,b,c])
    return fake_list

@pytest.fixture()
def clean_up_fixture() -> Iterator[None]:
    yield
    with SessionLocal() as session:
        session.execute(delete(CompanyModel).where(CompanyModel.corp_code.in_(["11111111", "22222222", "33333333"])))
        session.commit()

def test_ingest_companies(monkeypatch: pytest.MonkeyPatch, clean_up_fixture: None) -> None:
    monkeypatch.setattr(opendart_client, "fetch_companies", fake_fetch_companies)
    with SessionLocal() as session:
        fake_summary = opendart_service.ingest_companies(session) 
        assert fake_summary == opendart_service.CompanyIngestionSummary(total_fetched=3, list_loaded=2)
        response = client.get("/api/v1/companies/11111111")
        response2 = client.get("/api/v1/companies/33333333")
        assert response.status_code == 200
        assert response.json() == {
            "corp_code": "11111111",
            "corp_name": "FakeCompanyA",
            "stock_code": "111111",
        }
        assert response2.status_code == 404
        assert response2.json() == {
            "detail": "Company not found"
        }
