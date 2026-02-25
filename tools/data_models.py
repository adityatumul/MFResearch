from pydantic import BaseModel
from typing import Optional, List, Any

class MFQueryParams(BaseModel):
    """
    Structured parameters for mutual fund queries.

    Args:
        benchmark_index: Human-friendly index name (e.g., "NIFTY 100", "NIFTY 50").
                        Will be mapped to yfinance ticker internally.
    """
    category: str                           # e.g. "Large Cap"
    scheme_type: str                        # e.g. "Equity"
    min_return_3yr: Optional[float] = None  # e.g. 14.0
    min_return_1yr: Optional[float] = None
    min_return_5yr: Optional[float] = None
    min_aum_cr: Optional[float] = None      # Placeholder for future
    top_n: int = 5
    benchmark_index: str = "NIFTY 100"      # Human-friendly index name (not ticker)
    investment_horizon_yr: int = 3
    compare_with_index: bool = True
    plot_performance: bool = True

    def to_summary_string(self) -> str:
        """Serialize params to a human-readable summary for LLM context."""
        return (
            f"Top {self.top_n} {self.category} {self.scheme_type} funds "
            f"with 3yr return > {self.min_return_3yr}% "
            f"for {self.investment_horizon_yr} year horizon"
        )

class SchemeDetails(BaseModel):
    scheme_code: str
    scheme_name: str
    fund_house: Optional[str] = None
    scheme_type: Optional[str] = None
    scheme_category: Optional[str] = None
    nav: Optional[str] = None
    last_updated: Optional[str] = None

class SchemePerformance(BaseModel):
    scheme_name: str
    benchmark: Optional[str] = None
    nav_regular: Optional[str] = None
    nav_direct: Optional[str] = None
    return_1yr_regular: Optional[str] = None
    return_1yr_direct: Optional[str] = None
    return_3yr_regular: Optional[str] = None
    return_3yr_direct: Optional[str] = None
    return_5yr_regular: Optional[str] = None
    return_5yr_direct: Optional[str] = None


class HistoricalNav(BaseModel):
    """Historical NAV data for a mutual fund scheme."""
    scheme_code: str
    period: str
    data: List[dict]  # List of dicts with 'date' and 'nav' keys
