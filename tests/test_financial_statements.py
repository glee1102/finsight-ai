from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_get_financial_statement() -> None:
    response = client.get("/api/v1/companies/00126380/financial-statements/2025")
    assert response.status_code == 200
    assert response.json() == {
        "corp_code": "00126380", 
        "year": 2025,
        "revenue": 250,
        "net_income": 50,
        "total_assets": 1050
    }


def test_get_financial_statement_company_not_found() -> None:
    response = client.get("/api/v1/companies/99999999/financial-statements/2024")
    assert response.status_code == 404
    assert response.json() == {
        "detail": "Company not found"
    }

def test_get_financial_statement_not_found() -> None:
    response = client.get("/api/v1/companies/00112882/financial-statements/2025")
    assert response.status_code == 404
    assert response.json() == {
        "detail": "Financial Statement not found"
    }

def test_get_financial_statement_non_integer_year() -> None:
    response = client.get("/api/v1/companies/00126380/financial-statements/abc")
    assert response.status_code == 422
 