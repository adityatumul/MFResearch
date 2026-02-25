import json
import re
import ollama
from tools.data_models import MFQueryParams

SYSTEM_PROMPT = """
You are a financial query parser for Indian Mutual Funds.
Extract structured parameters from the user's query and return ONLY a valid JSON object.
No explanation, no markdown, no backticks, just raw JSON.

JSON fields:
- category: string (e.g. "Large Cap", "Mid Cap", "Small Cap", "Flexi Cap")
- scheme_type: string (e.g. "Equity", "Debt", "Hybrid")
- min_return_3yr: float or null
- min_return_1yr: float or null
- min_return_5yr: float or null
- min_aum_cr: float or null
- top_n: integer (default 5)
- benchmark_index: string (e.g. "NIFTY 50", "NIFTY 100", "NIFTY MIDCAP 100")
- investment_horizon_yr: integer
- compare_with_index: boolean
- plot_performance: boolean
"""

def parse_user_prompt(user_prompt: str) -> MFQueryParams:
    """Use Ollama llama3.2 to parse natural language prompt into MFQueryParams"""
    print("Parsing user prompt with Ollama...")

    response = ollama.chat(
        model="llama3.2",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt}
        ]
    )

    raw = response["message"]["content"]
    print(f"Raw Ollama response:\n{raw}")  # Debug line

    # Try to extract JSON block using regex
    json_match = re.search(r'\{.*\}', raw, re.DOTALL)
    if json_match:
        raw = json_match.group(0)
    else:
        raise ValueError(f"Could not find JSON in Ollama response: {raw}")

    params_dict = json.loads(raw)
    return MFQueryParams(**params_dict)
