import httpx
from datetime import date, timedelta
from dataclasses import dataclass

EDGAR_SUBMISSIONS_URL = "https://data.sec.gov/submissions/CIK{cik}.json"
EDGAR_ARCHIVES_BASE = "https://www.sec.gov/Archives/edgar/data"
HEADERS = {
    "User-Agent": "SECFilingDownloader/1.0 (personal research tool)",
    "Accept-Encoding": "gzip, deflate",
}


class SECFetchError(Exception):
    pass


@dataclass
class FilingMetadata:
    accession_number: str
    form_type: str
    filing_date: str  # YYYY-MM-DD
    primary_document: str
    report_date: str | None  # period of report, YYYY-MM-DD


async def fetch_filings(
    cik: str, form_types: list[str], years: int
) -> list[FilingMetadata]:
    """Fetch filing metadata from EDGAR submissions API."""
    url = EDGAR_SUBMISSIONS_URL.format(cik=cik)

    async with httpx.AsyncClient(headers=HEADERS, timeout=30) as client:
        resp = await client.get(url)
        if resp.status_code == 404:
            raise SECFetchError(f"CIK {cik} not found on EDGAR")
        resp.raise_for_status()
        data = resp.json()

    cutoff = date.today() - timedelta(days=years * 365 + 90)  # small buffer
    form_types_upper = {ft.upper() for ft in form_types}

    recent = data.get("filings", {}).get("recent", {})
    if not recent:
        raise SECFetchError("No filing data returned from EDGAR")

    forms = recent.get("form", [])
    dates = recent.get("filingDate", [])
    accessions = recent.get("accessionNumber", [])
    primary_docs = recent.get("primaryDocument", [])
    report_dates = recent.get("reportDate", [])

    results: list[FilingMetadata] = []
    for i in range(len(forms)):
        form = forms[i]
        if form.upper() not in form_types_upper:
            continue

        filing_date_str = dates[i]
        try:
            fd = date.fromisoformat(filing_date_str)
        except ValueError:
            continue

        if fd < cutoff:
            continue

        accession = accessions[i]
        primary_doc = primary_docs[i] if i < len(primary_docs) else ""
        report_date = report_dates[i] if i < len(report_dates) else None

        if not primary_doc:
            continue

        results.append(
            FilingMetadata(
                accession_number=accession,
                form_type=form,
                filing_date=filing_date_str,
                primary_document=primary_doc,
                report_date=report_date if report_date else None,
            )
        )

    return results


def build_filing_url(cik: str, filing: FilingMetadata) -> str:
    """Build the full URL to download a filing document from EDGAR."""
    cik_num = cik.lstrip("0")
    accession_no_dashes = filing.accession_number.replace("-", "")
    return f"{EDGAR_ARCHIVES_BASE}/{cik_num}/{accession_no_dashes}/{filing.primary_document}"
