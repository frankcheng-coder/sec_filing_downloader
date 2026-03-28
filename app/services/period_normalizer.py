from datetime import date


def determine_fiscal_period(
    form_type: str, report_date: str | None, filing_date: str
) -> str | None:
    """
    Attempt to derive a fiscal period string for naming.

    For 10-K: returns "{year}fy"
    For 10-Q: returns "{year}q{quarter}"
    Returns None if the period can't be determined.
    """
    date_str = report_date or filing_date
    try:
        d = date.fromisoformat(date_str)
    except (ValueError, TypeError):
        return None

    form_upper = form_type.upper().rstrip("/A")  # handle amended forms too

    if form_upper == "10-K":
        return f"{d.year}fy"
    elif form_upper == "10-Q":
        quarter = _month_to_quarter(d.month)
        return f"{d.year}q{quarter}"

    return None


def _month_to_quarter(month: int) -> int:
    """Map month to fiscal quarter (assumes standard calendar FY)."""
    if month <= 3:
        return 1
    elif month <= 6:
        return 2
    elif month <= 9:
        return 3
    else:
        return 4


def build_filename(
    ticker: str, form_type: str, report_date: str | None, filing_date: str
) -> str:
    """Build a standardized filename for a filing."""
    ticker_lower = ticker.lower()
    form_lower = form_type.lower().rstrip("/a").replace("-", "")  # "10k" or "10q"
    form_suffix = form_type.lower().rstrip("/a")  # "10-k" or "10-q"

    period = determine_fiscal_period(form_type, report_date, filing_date)

    if period:
        return f"{ticker_lower}-{period}-{form_suffix}.html"
    else:
        # Fallback to filing date
        return f"{ticker_lower}-{filing_date}-{form_suffix}.html"
