from app.schemas.financial_statement import FinancialStatement 
from app.core.exceptions import OpenDartError
from app.core.config import Config
import httpx2 
URL = "https://opendart.fss.or.kr/api/fnlttSinglAcntAll.json"

def fetch_financial_statement(corp_code: str, bsns_year: int, reprt_code: str = "11011", fs_div: str = "CFS") -> FinancialStatement | None:
    params = {
        "crtfc_key": Config.OPENDART_API_KEY,
        "corp_code": corp_code,
        "bsns_year": bsns_year,
        "reprt_code": reprt_code,
        "fs_div": fs_div
    }

    try:
        response = httpx2.get(URL, params=params, timeout=10.0)
    except httpx2.HTTPError as e:
        raise OpenDartError(
            f"openDART HTTP {e} for corp_code={corp_code}, bsns_year={bsns_year}"
        ) from e 
    
    if response.status_code != 200:
        raise OpenDartError(
            f"openDART HTTP {response.status_code} for corp_code={corp_code}, bsns_year={bsns_year}"
        )

    data = response.json()

    if data["status"] == "013":
        return None
    if data["status"] != "000":
        raise OpenDartError(
          f"OpenDART status {data['status']} ({data['message']}) for corp_code={corp_code}, bsns_year={bsns_year}"
        )
    total_assets = None
    revenue = None
    net_income = None

    for row in data["list"]:
        if row["sj_div"] == "BS" and row["account_id"] == "ifrs-full_Assets":
            total_assets = row["thstrm_amount"]
            
        if row["sj_div"] == "IS" and row["account_id"] == "ifrs-full_Revenue":
            revenue = row["thstrm_amount"]
            
        if row["sj_div"] == "IS" and row["account_id"] == "ifrs-full_ProfitLoss":
            net_income = row["thstrm_amount"]

    if total_assets is None or revenue is None or net_income is None:
        return None
    return FinancialStatement(corp_code = corp_code, year = bsns_year, revenue = revenue, net_income = net_income, total_assets = total_assets)
