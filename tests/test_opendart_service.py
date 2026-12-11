from app.schemas.financial_statement import FinancialStatement
from app.core.exceptions import OpenDartError
import pytest
from collections.abc import Iterator
from sqlalchemy import delete
from app.core.database import SessionLocal
from app.models.financial_statement import FinancialStatement as FinancialStatementModel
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
        
