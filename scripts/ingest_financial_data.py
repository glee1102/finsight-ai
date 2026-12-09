from app.core.database import SessionLocal
from app.services import opendart_service
def main() -> None:
    with SessionLocal() as session:
        summary = opendart_service.ingest_financial_statements(session, [2023,2024,2025])
        print(summary)
   
if __name__ == "__main__":
    main()

