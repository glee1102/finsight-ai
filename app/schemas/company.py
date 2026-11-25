from pydantic import BaseModel

class Company(BaseModel):
    corp_code: str
    corp_name: str
    stock_code: str | None = None
