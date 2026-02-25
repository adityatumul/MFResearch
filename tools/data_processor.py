import pandas as pd
from tools.mf_tools import get_equity_performance, get_scheme_nav_from_mfapi
from tools.data_models import MFQueryParams

def compute_return(nav_records: list, years: int) -> float:
    """Compute annualized CAGR return over given years from NAV history"""
    try:
        df = pd.DataFrame(nav_records)
        df["date"] = pd.to_datetime(df["date"], format="%d-%m-%Y")
        df = df.sort_values("date")
        df["nav"] = pd.to_numeric(df["nav"], errors="coerce")
        df = df.dropna()

        days = years * 365
        cutoff = df["date"].max() - pd.Timedelta(days=days)
        past_df = df[df["date"] >= cutoff]

        if past_df.empty:
            return 0.0

        past_nav = past_df.iloc[0]["nav"]
        current_nav = df.iloc[-1]["nav"]

        # CAGR formula
        cagr = ((current_nav / past_nav) ** (1 / years) - 1) * 100
        return round(cagr, 2)
    except Exception:
        print("An exception occurred while computing returns. Returning 0.0.")
        return 0.0

def filter_funds(params: MFQueryParams) -> pd.DataFrame:
    """Filter equity funds based on query parameters"""
    print("Fetching equity performance data... (this may take a moment)")
    all_funds = get_equity_performance()

    if "error" in all_funds:
        print(f"Error fetching funds: {all_funds['error']}")
        return pd.DataFrame()

    print(f"Total equity funds fetched: {len(all_funds)}")

    records = []
    checked = 0

    for scheme_code, details in all_funds.items():
        scheme_name = details.get("scheme_name", "")

        if params.category.lower() not in scheme_name.lower():
            continue
        if "direct" not in scheme_name.lower():
            continue
        if "growth" not in scheme_name.lower():
            continue

        checked += 1

        # Fetch historical NAV
        nav_data = get_scheme_nav_from_mfapi(scheme_code)
        nav_records = nav_data.get("data", [])

        if len(nav_records) < 100:
            continue

        ret_1yr = compute_return(nav_records, 1)
        ret_3yr = compute_return(nav_records, 3)
        ret_5yr = compute_return(nav_records, 5)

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
    """Fetch historical NAV for a list of scheme codes"""
    nav_data = {}
    for code in scheme_codes:
        print(f"Fetching NAV history for scheme {code}...")
        data = get_scheme_nav_from_mfapi(code)
        records = data.get("data", [])
        if records:
            df = pd.DataFrame(records)
            df["date"] = pd.to_datetime(df["date"], format="%d-%m-%Y")
            df = df.sort_values("date").set_index("date")
            df["nav"] = pd.to_numeric(df["nav"], errors="coerce")

            # Filter to last 3 years
            cutoff = df.index.max() - pd.DateOffset(years=3)
            df = df[df.index >= cutoff]
            nav_data[code] = df["nav"]
    return nav_data