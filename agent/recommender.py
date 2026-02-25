import ollama
import pandas as pd

def generate_recommendation(filtered_funds: pd.DataFrame,
                             params_summary: str) -> str:
    """Use Ollama to generate a fund recommendation based on filtered results"""

    funds_summary = filtered_funds[[
        "scheme_name", "return_1yr", "return_3yr", "return_5yr"
    ]].to_string(index=False)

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

    print("Generating AI recommendation...")
    response = ollama.chat(
        model="llama3.2",
        messages=[{"role": "user", "content": prompt}]
    )

    return response["message"]["content"]
