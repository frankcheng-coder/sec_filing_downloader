import httpx
import logging
from pathlib import Path

from app.models.schemas import FileResult, DownloadResponse
from app.services.ticker_resolver import resolve_ticker, TickerResolutionError
from app.services.sec_fetcher import fetch_filings, build_filing_url, SECFetchError
from app.services.period_normalizer import build_filename

logger = logging.getLogger(__name__)

DOWNLOADS_DIR = Path(__file__).resolve().parent.parent.parent / "downloads"
HEADERS = {
    "User-Agent": "SECFilingDownloader/1.0 (personal research tool)",
    "Accept-Encoding": "gzip, deflate",
}


async def download_filings(
    ticker: str, years: int, filing_types: list[str]
) -> DownloadResponse:
    """Main orchestrator: resolve ticker, fetch metadata, download files."""

    # 1. Resolve ticker
    company = await resolve_ticker(ticker)

    # 2. Fetch filing metadata from SEC
    filings = await fetch_filings(company.cik, filing_types, years)

    # 3. Prepare download directory
    ticker_dir = DOWNLOADS_DIR / company.ticker.lower()
    ticker_dir.mkdir(parents=True, exist_ok=True)

    # 4. Download each filing
    file_results: list[FileResult] = []
    downloaded_count = 0
    skipped_count = 0
    failed_count = 0

    # Deduplicate by filename to avoid downloading the same period twice
    # (e.g., amended filings). Keep the first (most recent) one.
    seen_filenames: set[str] = set()

    async with httpx.AsyncClient(headers=HEADERS, timeout=60) as client:
        for filing in filings:
            filename = build_filename(
                company.ticker, filing.form_type, filing.report_date, filing.filing_date
            )

            if filename in seen_filenames:
                continue
            seen_filenames.add(filename)

            filepath = ticker_dir / filename

            # Skip if already exists
            if filepath.exists():
                file_results.append(
                    FileResult(filename=filename, status="skipped", detail="already exists")
                )
                skipped_count += 1
                continue

            # Download
            try:
                url = build_filing_url(company.cik, filing)
                logger.info(f"Downloading {url} -> {filename}")
                resp = await client.get(url, follow_redirects=True)
                resp.raise_for_status()

                filepath.write_bytes(resp.content)
                file_results.append(FileResult(filename=filename, status="downloaded"))
                downloaded_count += 1

            except httpx.HTTPStatusError as e:
                logger.error(f"HTTP error downloading {filename}: {e}")
                file_results.append(
                    FileResult(
                        filename=filename,
                        status="failed",
                        detail=f"HTTP {e.response.status_code}",
                    )
                )
                failed_count += 1
            except Exception as e:
                logger.error(f"Error downloading {filename}: {e}")
                file_results.append(
                    FileResult(filename=filename, status="failed", detail=str(e))
                )
                failed_count += 1

    return DownloadResponse(
        ticker=company.ticker,
        companyName=company.company_name,
        cik=company.cik,
        found=len(file_results),
        downloaded=downloaded_count,
        skipped=skipped_count,
        failed=failed_count,
        files=file_results,
    )
