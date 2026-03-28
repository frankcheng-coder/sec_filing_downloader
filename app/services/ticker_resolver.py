import httpx

SEC_COMPANY_TICKERS_URL = "https://www.sec.gov/files/company_tickers.json"
HEADERS = {
    "User-Agent": "SECFilingDownloader/1.0 (personal research tool)",
    "Accept-Encoding": "gzip, deflate",
}


class TickerResolutionError(Exception):
    pass


class CompanyInfo:
    def __init__(self, ticker: str, company_name: str, cik: str):
        self.ticker = ticker
        self.company_name = company_name
        self.cik = cik  # zero-padded 10-digit CIK


async def resolve_ticker(ticker: str) -> CompanyInfo:
    """Resolve a ticker symbol to company name and CIK using SEC's company_tickers.json."""
    normalized = ticker.strip().upper()
    if not normalized:
        raise TickerResolutionError("Ticker cannot be empty")

    async with httpx.AsyncClient(headers=HEADERS, timeout=30) as client:
        resp = await client.get(SEC_COMPANY_TICKERS_URL)
        resp.raise_for_status()
        data = resp.json()

    for entry in data.values():
        if entry.get("ticker", "").upper() == normalized:
            cik_raw = entry["cik_str"]
            cik_padded = str(cik_raw).zfill(10)
            return CompanyInfo(
                ticker=normalized,
                company_name=entry["title"],
                cik=cik_padded,
            )

    raise TickerResolutionError(f"Ticker '{normalized}' not found in SEC database")
