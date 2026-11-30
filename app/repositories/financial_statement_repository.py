from app.schemas.financial_statement import FinancialStatement

def get_all_financial_statements() -> list[FinancialStatement]: 
    return [
        FinancialStatement(corp_code="00126380", year=2024, revenue=300, net_income=100, total_assets=1000),
        FinancialStatement(corp_code="00126380", year=2025, revenue=250, net_income=50, total_assets=1050),
        FinancialStatement(corp_code="00112882", year=2024, revenue=100, net_income=20, total_assets=500)
]

def find_financial_statements(corp_code:str, year:int | None = None) -> list[FinancialStatement]: #returns a list of financial statements based on company
    results = []
    for financial_statement in get_all_financial_statements():
        if financial_statement.corp_code == corp_code:
            if year is None or financial_statement.year == year:
                results.append(financial_statement)
    return results

def find_financial_statement(corp_code: str, year: int) -> FinancialStatement | None: #returns a single financial statement about a company in that year
    for financial_statement in get_all_financial_statements():
        if financial_statement.corp_code == corp_code:
            if financial_statement.year == year:
                return financial_statement
    return None

