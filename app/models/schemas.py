from pydantic import BaseModel, Field
from enum import Enum


class FilingType(str, Enum):
    TEN_K = "10-K"
    TEN_Q = "10-Q"


class DownloadRequest(BaseModel):
    ticker: str = Field(..., min_length=1, max_length=10)
    years: int = Field(default=5, ge=1, le=30)
    filing_types: list[FilingType] = Field(alias="filingTypes")

    model_config = {"populate_by_name": True}


class FileResult(BaseModel):
    filename: str
    status: str  # "downloaded", "skipped", "failed"
    detail: str | None = None


class DownloadResponse(BaseModel):
    ticker: str
    company_name: str = Field(alias="companyName", serialization_alias="companyName")
    cik: str
    found: int
    downloaded: int
    skipped: int
    failed: int
    files: list[FileResult]

    model_config = {"populate_by_name": True}


class ErrorResponse(BaseModel):
    error: str
    detail: str | None = None
