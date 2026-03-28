# SEC Filing Downloader

A tool to download historical 10-K and 10-Q filings from SEC/EDGAR for any public company by ticker symbol.

## Setup

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
uvicorn app.main:app --reload
```

Then open http://127.0.0.1:8000 in your browser.

## Usage

1. Enter a ticker symbol (e.g., `TSLA`, `AAPL`)
2. Set lookback years (default: 5)
3. Choose filing types: 10-K, 10-Q, or both
4. Click **Download Filings**

Downloaded files are saved to `downloads/{ticker}/` with standardized names:
- 10-Q: `tsla-2025q1-10q.html`
- 10-K: `tsla-2024fy-10k.html`
- Fallback: `tsla-2025-04-24-10q.html` (when fiscal period can't be determined)

## API

**POST** `/api/download-filings`

```json
{
  "ticker": "TSLA",
  "years": 5,
  "filingTypes": ["10-K", "10-Q"]
}
```

Returns structured JSON with company info, filing counts, and per-file download status.

## Project Structure

```
app/
  main.py              # FastAPI app entry point
  api/routes.py        # API endpoint
  services/
    ticker_resolver.py # Ticker -> CIK resolution via SEC
    sec_fetcher.py     # EDGAR filing metadata fetching
    period_normalizer.py # Fiscal period detection + filename generation
    downloader.py      # Download orchestrator
  models/schemas.py    # Pydantic request/response models
  templates/index.html # Frontend UI
  static/style.css     # Styles
downloads/             # Downloaded filings (per-ticker subdirectories)
```

## Environment Variables

None required. The tool uses SEC's public APIs with no authentication needed.

**Note:** SEC requires a descriptive `User-Agent` header. The default is set to `SECFilingDownloader/1.0 (personal research tool)`. If you get rate-limited, you may want to add your email to the User-Agent string in the service files.

## Limitations (v1)

- Downloads HTML filings only (no PDF conversion)
- Fiscal period detection assumes standard calendar fiscal year
- No overwrite mode (existing files are skipped)
- Synchronous request handling (no background job queue)
- SEC rate limiting may affect large batch downloads
- Does not fetch from company IR websites (SEC-only)
