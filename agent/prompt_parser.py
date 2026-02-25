import json
import re
from typing import Optional, Callable, Any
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
- benchmark_index: string (e.g. "NIFTY 100", "NIFTY 50", "NIFTY MIDCAP 100")
- investment_horizon_yr: integer
- compare_with_index: boolean
- plot_performance: boolean
"""

def _extract_json(raw_text: str) -> dict:
    """
    Extract JSON object from raw text using multiple strategies.

    Attempts:
    1. Direct json.loads() on the raw text.
    2. Regex search for {...} pattern.
    3. Find first '{' and match closing '}'.

    Args:
        raw_text: Raw response text that should contain JSON.

    Returns:
        Parsed dict.

    Raises:
        ValueError: If no valid JSON is found.
    """
    # Strategy 1: Direct parse
    try:
        return json.loads(raw_text)
    except json.JSONDecodeError:
        pass

    # Strategy 2: Regex find {...}
    json_match = re.search(r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}', raw_text, re.DOTALL)
    if json_match:
        try:
            return json.loads(json_match.group(0))
        except json.JSONDecodeError:
            pass

    # Strategy 3: Find first '{' and matching '}'
    start_idx = raw_text.find('{')
    if start_idx != -1:
        depth = 0
        for i in range(start_idx, len(raw_text)):
            if raw_text[i] == '{':
                depth += 1
            elif raw_text[i] == '}':
                depth -= 1
                if depth == 0:
                    try:
                        return json.loads(raw_text[start_idx:i+1])
                    except json.JSONDecodeError:
                        break

    raise ValueError(f"Could not extract valid JSON from response: {raw_text[:200]}...")

def parse_user_prompt(
    user_prompt: str,
    llm_client: Optional[Callable] = None,
    debug: bool = False
) -> MFQueryParams:
    """
    Parse natural language prompt into structured MFQueryParams.

    Args:
        user_prompt: Natural language query from user.
        llm_client: Optional callable(messages: list) -> dict with 'message' key containing response.
                   If None, raises RuntimeError.
                   Expected signature: llm_client(messages=[...]) -> {"message": {"content": "..."}}
        debug: If True, print intermediate results.

    Returns:
        MFQueryParams object.

    Raises:
        RuntimeError: If llm_client is None.
        ValueError: If JSON extraction or model validation fails.
    """
    if llm_client is None:
        raise RuntimeError(
            "LLM client required. Pass llm_client=ollama.chat or similar. "
            "For testing, use a mock callable that returns {\"message\": {\"content\": \"...\"}}"
        )

    if debug:
        print("Parsing user prompt with LLM...")

    response = llm_client(
        model="llama3.2",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt}
        ]
    )

    raw = response["message"]["content"]

    if debug:
        print(f"Raw LLM response:\n{raw}")

    # Extract and parse JSON robustly
    try:
        params_dict = _extract_json(raw)
    except ValueError as e:
        raise ValueError(f"Failed to extract JSON from LLM response: {e}")

    # Validate against MFQueryParams schema
    try:
        params = MFQueryParams(**params_dict)
    except Exception as e:
        raise ValueError(f"LLM response does not match MFQueryParams schema: {e}")

    if debug:
        print(f"Parsed params: {params}")

    return params
