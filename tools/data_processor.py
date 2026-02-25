import pandas as pd
from tools.mf_tools import get_equity_performance, get_scheme_nav_from_mfapi
from tools.data_models import MFQueryParams

def compute_return(nav_records: list, years: int) -> float:
    """
    Compute annualized CAGR return over given years from NAV history.

    Args:
        nav_records: List of dicts with 'date' (str, format DD-MM-YYYY) and 'nav' (str/float) keys.
        years: Number of years to compute return over.

    Returns:
        Annualized CAGR as float, rounded to 2 decimals.

    Raises:
        ValueError: If nav_records has insufficient data or is empty.
        KeyError: If nav_records dicts lack required 'date' or 'nav' keys.
    """
    if not nav_records:
        raise ValueError("nav_records cannot be empty")

    try:
        df = pd.DataFrame(nav_records)
        df["date"] = pd.to_datetime(df["date"], format="%d-%m-%Y")
        df = df.sort_values("date")
        df["nav"] = pd.to_numeric(df["nav"], errors="coerce")
        df = df.dropna(subset=["nav"])

        if df.empty:
            raise ValueError("No valid NAV data after parsing")

        # Calculate cutoff date (years in the past)
        latest_date = df["date"].max()
        cutoff_date = latest_date - pd.DateOffset(years=years)

        # Find the NAV closest to but NOT after the cutoff (i.e., the past NAV)
        past_records = df[df["date"] <= cutoff_date]
        if past_records.empty:
            raise ValueError(f"Insufficient history: only {(latest_date - df['date'].min()).days / 365.25:.1f} years available, requested {years}")

        # Use the latest record <= cutoff (closest to the cutoff date)
        past_nav = past_records.iloc[-1]["nav"]
        current_nav = df.iloc[-1]["nav"]

        if past_nav <= 0 or current_nav <= 0:
            raise ValueError("NAV values must be positive")

        # CAGR = (Ending Value / Beginning Value)^(1/years) - 1
        cagr = ((current_nav / past_nav) ** (1 / years) - 1) * 100
        return round(cagr, 2)
    except (ValueError, KeyError) as e:
        # Re-raise with context so caller knows what went wrong
        raise ValueError(f"Failed to compute return for {years} years: {e}")

def _matches_criteria(scheme_name: str, params: MFQueryParams) -> bool:
    """
    Check if a scheme name matches the query criteria filters.

    This is a heuristic check based on name substrings. In production,
    prefer structured metadata fields over name matching.
    """
    name_lower = scheme_name.lower()
    return (
        params.category.lower() in name_lower
        and "direct" in name_lower
        and "growth" in name_lower
    )

def filter_funds(params: MFQueryParams) -> pd.DataFrame:
    """
    Filter equity funds based on query parameters.

    Args:
        params: MFQueryParams object with filtering criteria.

    Returns:
        DataFrame with filtered funds, sorted by 3-year return (descending),
        limited to top_n. Columns: scheme_code, scheme_name, return_1yr, return_3yr, return_5yr, nav.
        Returns empty DataFrame if no funds match or fetch fails.
    """
    print("Fetching equity performance data... (this may take a moment)")
    all_funds = get_equity_performance()

    if "error" in all_funds:
        print(f"Error fetching funds: {all_funds['error']}")
        return pd.DataFrame()

    print(f"Total equity funds fetched: {len(all_funds)}")

    records = []

    for scheme_code, details in all_funds.items():
        scheme_name = details.get("scheme_name", "")

        # Use consolidated criteria check
        if not _matches_criteria(scheme_name, params):
            continue

        # Fetch historical NAV
        nav_data = get_scheme_nav_from_mfapi(scheme_code)
        nav_records = nav_data.get("data", [])

        if len(nav_records) < 100:
            continue

        # Compute returns; skip this fund if any return computation fails
        try:
            ret_1yr = compute_return(nav_records, 1)
            ret_3yr = compute_return(nav_records, 3)
            ret_5yr = compute_return(nav_records, 5)
        except ValueError:
            # Log and skip funds with insufficient history or invalid data
            continue

        # Apply return filters
        if params.min_return_3yr and ret_3yr < params.min_return_3yr:
            continue
        if params.min_return_1yr and ret_1yr < params.min_return_1yr:
            continue
        if params.min_return_5yr and ret_5yr < params.min_return_5yr:
            continue

        records.append({
            "scheme_code": scheme_code,
            "scheme_name": scheme_name,
            "return_1yr": ret_1yr,
            "return_3yr": ret_3yr,
            "return_5yr": ret_5yr,
            "nav": nav_records[0].get("nav", "N/A") if nav_records else "N/A"
        })

    df = pd.DataFrame(records)
    if df.empty:
        print("No funds matched the criteria.")
        return df

    df = df.sort_values("return_3yr", ascending=False).head(params.top_n)
    return df.reset_index(drop=True)


def get_nav_history_for_funds(scheme_codes: list, period: str = "3y") -> dict:
    """
    Fetch historical NAV for a list of scheme codes.

    Args:
        scheme_codes: List of scheme code strings.
        period: Period to filter to (e.g., "3y", "5y"). Currently supports years suffix.
                Converts "3y" to DateOffset(years=3).

    Returns:
        Dict mapping scheme_code (str) -> pd.Series of NAV values indexed by date.
        Skips schemes with no valid data.
    """
    nav_data = {}

    # Parse period string (e.g., "3y" -> 3)
    period_years = 3  # default
    if period.endswith("y"):
        try:
            period_years = int(period[:-1])
        except (ValueError, IndexError):
            print(f"Warning: Could not parse period '{period}', using default 3 years")

    for code in scheme_codes:
        print(f"Fetching NAV history for scheme {code}...")
        data = get_scheme_nav_from_mfapi(code)
        records = data.get("data", [])
        if records:
            try:
                df = pd.DataFrame(records)
                df["date"] = pd.to_datetime(df["date"], format="%d-%m-%Y")
                df = df.sort_values("date").set_index("date")
                df["nav"] = pd.to_numeric(df["nav"], errors="coerce")

                # Filter to requested period
                cutoff = df.index.max() - pd.DateOffset(years=period_years)
                df = df[df.index >= cutoff]

                if not df.empty:
                    nav_data[code] = df["nav"]
            except Exception as e:
                print(f"Warning: Could not process NAV data for {code}: {e}")
                continue

    return nav_data