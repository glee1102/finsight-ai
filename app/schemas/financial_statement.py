from pydantic import BaseModel

class FinancialStatement(BaseModel):
    corp_code: str
    year: int
    revenue: int
    net_income: int
    total_assets: int
