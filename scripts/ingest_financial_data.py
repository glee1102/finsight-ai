from app.core.database import SessionLocal
from app.services import opendart_service
import logging
import os

logger = logging.getLogger(__name__)

def main() -> None:
    os.makedirs("logs/", exist_ok=True)
    logging.basicConfig(level=logging.INFO, handlers=[logging.StreamHandler(), logging.FileHandler("logs/ingest_financial_data.log")])
    logging.getLogger("httpx2").setLevel(level=logging.WARNING)
    with SessionLocal() as session:
        summary = opendart_service.ingest_financial_statements(session, [2023,2024,2025])
        logger.info("Finished: %s", summary)

if __name__ == "__main__":
    main()

