from app.core.database import SessionLocal
from app.services import opendart_service

def main() -> None:
    with SessionLocal() as session:
        summary = opendart_service.ingest_companies(session)
        print(f"Fetched {summary.total_fetched} companies from OpenDart, loaded {summary.list_loaded} listed companies")
    
if __name__ == "__main__":
    main()
