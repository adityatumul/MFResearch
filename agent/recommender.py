from typing import Optional, Callable
import pandas as pd

def generate_recommendation(
    filtered_funds: pd.DataFrame,
    params_summary: str,
    llm_client: Optional[Callable] = None,
    max_chars: int = 5000
) -> str:
    """
    Use LLM to generate a fund recommendation based on filtered results.

    Args:
        filtered_funds: DataFrame with fund data (columns: scheme_name, return_1yr, return_3yr, return_5yr).
        params_summary: Human-readable summary of query parameters.
        llm_client: Optional callable(messages: list) -> dict with 'message' key containing response.
                   If None, raises RuntimeError.
                   Expected signature: llm_client(messages=[...]) -> {"message": {"content": "..."}}
        max_chars: Maximum characters for funds summary to avoid huge prompts (default 5000).

    Returns:
        LLM-generated recommendation string.

    Raises:
        RuntimeError: If llm_client is None.
        ValueError: If filtered_funds is empty.
    """
    if llm_client is None:
        raise RuntimeError(
            "LLM client required. Pass llm_client=ollama.chat or similar. "
            "For testing, use a mock callable that returns {\"message\": {\"content\": \"...\"}}"
        )

    if filtered_funds.empty:
        raise ValueError("filtered_funds cannot be empty")

    # Build funds summary with size limit
    required_cols = ["scheme_name", "return_1yr", "return_3yr", "return_5yr"]
    if not all(col in filtered_funds.columns for col in required_cols):
        raise ValueError(f"filtered_funds must contain columns: {required_cols}")

    funds_summary = filtered_funds[required_cols].to_string(index=False)

    # Truncate if too large
    if len(funds_summary) > max_chars:
        funds_summary = funds_summary[:max_chars] + "\n... (truncated)"

    prompt = f"""
You are an expert Indian Mutual Fund advisor.

The user asked: {params_summary}

Based on the analysis, here are the top filtered funds:
{funds_summary}

Please provide:
1. A brief analysis of each fund
2. Your top recommendation for the given investment horizon
3. Key reasons for your recommendation
4. Any risks to be aware of

Keep your response concise and practical.
"""

    response = llm_client(
        model="llama3.2",
        messages=[{"role": "user", "content": prompt}]
    )

    return response["message"]["content"]
