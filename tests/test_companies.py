from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_list_companies() -> None:
    response = client.get("/api/v1/companies")
    assert response.status_code == 200
    assert response.json() == [{
        "corp_code": "00126380", 
        "corp_name": "Samsung Electronics",
        "stock_code": "005930",
    },
    {
        "corp_code": "00112882",
        "corp_name": "Kyobo",
        "stock_code": None
    }
]
    
def test_get_company() -> None:
    response = client.get("/api/v1/companies/00126380")
    assert response.status_code == 200
    assert response.json() == {
        "corp_name": "Samsung Electronics",
        "corp_code": "00126380",
        "stock_code": "005930"
    }

def test_get_company_not_found() -> None:
    response = client.get("/api/v1/companies/99999999")
    assert response.status_code == 404
    assert response.json() == { 
        "detail": "Company not found"
    }
