from dataclasses import dataclass
from sqlalchemy.orm import Session
from app.repositories import company_repository, financial_statement_repository
from app.clients import opendart_client
from app.core.exceptions import OpenDartError

@dataclass
class IngestionSummary:
    attempted: int = 0
    loaded: int = 0
    skipped: int = 0
    failed: int = 0 

@dataclass
class CompanyIngestionSummary:
    total_fetched: int = 0
    list_loaded: int = 0

def ingest_financial_statements(session: Session, years: list[int]) -> IngestionSummary:
    summary = IngestionSummary()
    companies = company_repository.find_all_companies(session)
    for company in companies:
        for year in years:
            summary.attempted += 1
            try:
                financial_statement = opendart_client.fetch_financial_statement(company.corp_code, year)
            except OpenDartError: 
                session.rollback()
                summary.failed += 1
                continue

            if financial_statement is None:
                summary.skipped += 1
            else: 
                financial_statement_repository.upsert_financial_statement(session, financial_statement)
                session.commit()
                summary.loaded += 1
    return summary

def ingest_companies(session: Session) -> CompanyIngestionSummary:
    summary = CompanyIngestionSummary()
    company_list = opendart_client.fetch_companies()
    listed = []
    for company in company_list:
        if company.stock_code is not None:
            listed.append(company)
    company_repository.upsert_companies(session, listed)
    session.commit()
    summary.list_loaded = len(listed)
    summary.total_fetched = len(company_list)
    return summary
