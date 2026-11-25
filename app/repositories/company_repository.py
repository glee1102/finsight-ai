from app.schemas.company import Company

def get_companies():
    return [
    Company(corp_code = "00126380", corp_name = "Samsung Electronics", stock_code = "005930")
]
