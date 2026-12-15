from app.schemas.financial_statement import FinancialStatement
from app.schemas.company import Company 
from app.core.exceptions import OpenDartError
from app.core.config import Config
import httpx2, zipfile, io
import xml.etree.ElementTree as ET

FINANCIAL_STATEMENT_URL = "https://opendart.fss.or.kr/api/fnlttSinglAcntAll.json"
CORP_CODE_URL = "https://opendart.fss.or.kr/api/corpCode.xml"

def fetch_financial_statement(corp_code: str, bsns_year: int, reprt_code: str = "11011", fs_div: str = "CFS") -> FinancialStatement | None:
    params = {
        "crtfc_key": Config.OPENDART_API_KEY,
        "corp_code": corp_code,
        "bsns_year": bsns_year,
        "reprt_code": reprt_code,
        "fs_div": fs_div
    }

    try:
        response = httpx2.get(FINANCIAL_STATEMENT_URL, params=params, timeout=10.0)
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
            
        if row["sj_div"] in ["IS", "CIS"] and row["account_id"] == "ifrs-full_Revenue":
            revenue = row["thstrm_amount"]
            
        if row["sj_div"] in ["IS", "CIS"] and row["account_id"] == "ifrs-full_ProfitLoss":
            net_income = row["thstrm_amount"]

    if total_assets is None or revenue is None or net_income is None:
        return None
    return FinancialStatement(corp_code = corp_code, year = bsns_year, revenue = revenue, net_income = net_income, total_assets = total_assets)

def fetch_companies() -> list[Company]:
    params = {"crtfc_key": Config.OPENDART_API_KEY}
    try:
        response = httpx2.get(CORP_CODE_URL, params=params, timeout=60.0)
    except httpx2.HTTPError as e:
            raise OpenDartError(
                f"openDART HTTP error fetching company list: {e}") from e 
    
    if response.status_code != 200:
            raise OpenDartError(
                f"openDART HTTP error fetching company list: {response.status_code}") 

    content = response.content

    try:
        with zipfile.ZipFile(io.BytesIO(content)) as zf:
            xml_bytes = zf.read("CORPCODE.xml")
    except (zipfile.BadZipFile, KeyError) as e:
        raise OpenDartError(
            f"OpenDART company list response was not a valid ZIP or is missing CORPCODE.xml: {e}") from e

    try:
        root = ET.fromstring(xml_bytes)
    except ET.ParseError as e:
        raise OpenDartError(
            f"OpenDART company list XML could not be parsed: {e}") from e

    companies = []
    for item in root.iter("list"):
        stock_code = item.findtext("stock_code").strip()
        companies.append(
            Company(
                corp_code=item.findtext("corp_code"),
                corp_name=item.findtext("corp_name"),
                stock_code=stock_code or None
            )
        )
    return companies
