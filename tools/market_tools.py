import yfinance as yf
import pandas as pd

# Mapping of common index names to yfinance tickers
# TODO: Add more tickers if more categories can be requested in the future
INDEX_TICKER_MAP = {
    "NIFTY 50": "^NSEI",
    "NIFTY 100": "^CNX100",
    "NIFTY MIDCAP 100": "^CNXMDCP100",
    "NIFTY SMALLCAP 100": "^CNXSC",
    "NIFTY NEXT 50": "^NSMIDCP",
    "SENSEX": "^BSESN"
}

def get_index_historical_data(index_name: str, period: str = "3y") -> pd.DataFrame:
    """Fetch historical data for a NIFTY index using yfinance"""
    try:
        ticker = INDEX_TICKER_MAP.get(index_name, index_name)
        data = yf.download(ticker, period=period, progress=False)
        data = data[["Close"]].rename(columns={"Close": "index_nav"})
        data.index = pd.to_datetime(data.index)
        return data
    except Exception as e:
        print(f"Error fetching index data: {e}")
        return pd.DataFrame()

def normalize_to_100(series: pd.Series) -> pd.Series:
    """Normalize a price series to start at 100 for comparison"""
    return (series / series.iloc[0]) * 100