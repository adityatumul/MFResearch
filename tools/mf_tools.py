import json
import requests

def search_scheme_by_name(name: str) -> dict:
    """Search all schemes and filter by name keyword"""
    try:
        url = "https://api.mfapi.in/mf"
        response = requests.get(url, timeout=15)
        all_funds = response.json()
        return {
            str(fund["schemeCode"]): fund["schemeName"]
            for fund in all_funds
            if name.lower() in fund["schemeName"].lower()
        }
    except Exception as e:
        return {"error": str(e)}

def get_equity_performance() -> dict:
    """
    Fetch open-ended equity fund list directly from mfapi.in
    Returns a dict keyed by scheme_code with scheme details.
    """
    try:
        url = "https://api.mfapi.in/mf"
        response = requests.get(url, timeout=15)
        all_funds = response.json()  # This is a list

        # Convert list to dict keyed by scheme_code
        equity_keywords = ["equity", "large cap", "mid cap", "small cap",
                           "flexi cap", "elss", "multi cap"]

        result = {}
        for fund in all_funds:
            scheme_name = fund.get("schemeName", "").lower()
            if any(kw in scheme_name for kw in equity_keywords):
                code = str(fund["schemeCode"])
                result[code] = {
                    "scheme_name": fund.get("schemeName", ""),
                    "scheme_code": code
                }
        return result

    except Exception as e:
        return {"error": str(e)}

def get_scheme_nav_from_mfapi(scheme_code: str) -> dict:
    """
    Fetch detailed NAV history for a specific scheme from mfapi.in
    """
    try:
        url = f"https://api.mfapi.in/mf/{scheme_code}"
        response = requests.get(url, timeout=15)
        return response.json()
    except Exception as e:
        return {"error": str(e)}