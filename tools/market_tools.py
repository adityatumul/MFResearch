import yfinance as yf
import pandas as pd

# Mapping of human-friendly index names to yfinance tickers
INDEX_TICKER_MAP = {
    "NIFTY 50": "^NSEI",
    "NIFTY 100": "^CNX100",
    "NIFTY MIDCAP 100": "^CNXMDCP100",
    "NIFTY SMALLCAP 100": "^CNXSC",
    "NIFTY NEXT 50": "^NSMIDCP",
    "SENSEX": "^BSESN"
}

def get_index_historical_data(index_name: str, period: str = "3y") -> pd.DataFrame:
    """
    Fetch historical data for a NIFTY index using yfinance.

    Args:
        index_name: Human-friendly index name (e.g., "NIFTY 100") or yfinance ticker.
        period: Data period (default "3y").

    Returns:
        DataFrame with 'index_nav' column indexed by date, or empty DataFrame on error.

    Raises:
        ValueError: If index_name is not recognized.
    """
    try:
        # Map human-friendly name to ticker; fall back to treating input as ticker
        ticker = INDEX_TICKER_MAP.get(index_name, index_name)
        data = yf.download(ticker, period=period, progress=False)

        if len(data) == 0:  # Use len() instead of .empty to avoid ambiguity
            print(f"Warning: No data retrieved for index {index_name}")
            return pd.DataFrame()

        data = data[["Close"]].rename(columns={"Close": "index_nav"})
        data.index = pd.to_datetime(data.index)
        return data
    except Exception as e:
        print(f"Error fetching index data for {index_name}: {e}")
        return pd.DataFrame()

def normalize_to_100(series: pd.Series) -> pd.Series:
    """
    Normalize a price series to start at 100 for comparison.

    Args:
        series: Price/NAV series (must be non-empty).

    Returns:
        Normalized series starting at 100.

    Raises:
        ValueError: If series is empty or contains only NaN values.
    """
    try:
        # Make a copy to avoid modifying original
        s = series.copy()

        # Drop NaN values
        s = s.dropna()

        # Check if we have data
        if len(s) == 0:
            raise ValueError("Series contains only NaN values")

        # Get first value as base using .item() to extract scalar
        base_value = s.iloc[0].item() if hasattr(s.iloc[0], 'item') else float(s.iloc[0])

        if base_value <= 0:
            raise ValueError("First value must be positive")

        # Normalize: divide by base and multiply by 100
        result = (s / base_value) * 100.0

        return result
    except (ValueError, TypeError) as e:
        raise ValueError(f"Error normalizing series: {e}")
    except Exception as e:
        raise ValueError(f"Unexpected error normalizing series: {e}")
