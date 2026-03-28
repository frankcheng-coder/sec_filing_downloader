import logging
from fastapi import APIRouter, HTTPException

from app.models.schemas import DownloadRequest, DownloadResponse, ErrorResponse
from app.services.downloader import download_filings
from app.services.ticker_resolver import TickerResolutionError
from app.services.sec_fetcher import SECFetchError

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api")


@router.post(
    "/download-filings",
    response_model=DownloadResponse,
    responses={400: {"model": ErrorResponse}, 404: {"model": ErrorResponse}},
)
async def download_filings_endpoint(request: DownloadRequest):
    try:
        result = await download_filings(
            ticker=request.ticker,
            years=request.years,
            filing_types=[ft.value for ft in request.filing_types],
        )
        return result
    except TickerResolutionError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except SECFetchError as e:
        raise HTTPException(status_code=502, detail=str(e))
    except Exception as e:
        logger.exception("Unexpected error during filing download")
        raise HTTPException(status_code=500, detail=f"Internal error: {e}")
