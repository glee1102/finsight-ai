from fastapi.testclient import TestClient
from app.main import app 

client = TestClient(app)

def test_read_root() -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {
        "welcome_message": "Welcome to FinSightAI"
    }
