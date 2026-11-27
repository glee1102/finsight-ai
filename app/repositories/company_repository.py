from app.schemas.company import Company

def get_all_companies() -> list[Company]:
    return [
    Company(corp_code = "00126380", corp_name = "Samsung Electronics", stock_code = "005930"),
    Company(corp_code = "00112882", corp_name = "Kyobo")
]

def find_company(corp_code: str) -> Company | None:
    for company in get_all_companies():
        if company.corp_code == corp_code:
            return company
    return None


