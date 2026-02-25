from pydantic import BaseModel
from typing import Optional

class MFQueryParams(BaseModel):
    category: str                           # e.g. "Large Cap"
    scheme_type: str                        # e.g. "Equity"
    min_return_3yr: Optional[float] = None  # e.g. 14.0
    min_return_1yr: Optional[float] = None
    min_return_5yr: Optional[float] = None
    min_aum_cr: Optional[float] = None      # Placeholder for future
    top_n: int = 5
    benchmark_index: str = "^CNX100"        # yfinance ticker for NIFTY 100
    investment_horizon_yr: int = 3
    compare_with_index: bool = True
    plot_performance: bool = True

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
    scheme_code: str
    period: str
    data: list