from typing import Optional, Callable
import ollama
from agent.prompt_parser import parse_user_prompt
from agent.recommender import generate_recommendation
from tools.data_processor import filter_funds, get_nav_history_for_funds
from tools.market_tools import get_index_historical_data
from tools.visualizer import plot_fund_vs_index

def run_agent(
    user_prompt: str,
    llm_client: Optional[Callable] = None,
    show_plot: bool = False,
    debug: bool = False
):
    """
    Run the mutual fund research agent.

    Args:
        user_prompt: Natural language query from user.
        llm_client: Optional callable for LLM requests. If None, uses ollama.chat.
                   Expected signature: llm_client(messages=[...]) -> {"message": {"content": "..."}}
        show_plot: If True, display the performance chart (default False for library use).
        debug: If True, print debug information.
    """
    # Default to ollama if not provided
    if llm_client is None:
        llm_client = ollama.chat

    print("\n" + "="*60)
    print("MUTUAL FUND RESEARCH MINI-AGENT")
    print("="*60)

    # Step 1: Parse prompt
    print("\n[Step 1] Parsing your query...")
    params = parse_user_prompt(user_prompt, llm_client=llm_client, debug=debug)
    print(f"Understood: Top {params.top_n} {params.category} {params.scheme_type} funds")
    print(f"Filters: 3yr return > {params.min_return_3yr}%")

    # Step 2: Filter funds
    print("\n[Step 2] Filtering funds...")
    filtered_funds = filter_funds(params)
    if filtered_funds.empty:
        print("No funds found matching your criteria.")
        return

    print(f"\nTop {len(filtered_funds)} funds found:")
    print(filtered_funds[["scheme_name", "return_1yr", "return_3yr", "return_5yr"]].to_string(index=False))

    # Step 3: Fetch historical NAV
    print("\n[Step 3] Fetching historical NAV data...")
    scheme_codes = filtered_funds["scheme_code"].tolist()
    fund_names = dict(zip(filtered_funds["scheme_code"], filtered_funds["scheme_name"]))
    nav_data = get_nav_history_for_funds(scheme_codes, period="3y")

    # Step 4: Fetch index data
    print(f"\n[Step 4] Fetching {params.benchmark_index} index data...")
    index_data = get_index_historical_data(params.benchmark_index, period="3y")

    # Step 5: Plot
    if params.plot_performance:
        print("\n[Step 5] Generating performance chart...")
        plot_fund_vs_index(
            nav_data=nav_data,
            index_data=index_data,
            fund_names=fund_names,
            index_name=params.benchmark_index,
            show=show_plot,
            save=True
        )

    # Step 6: AI Recommendation
    print("\n[Step 6] Generating AI recommendation...")
    recommendation = generate_recommendation(
        filtered_funds,
        params.to_summary_string(),
        llm_client=llm_client
    )
    print("\n" + "="*60)
    print("AI RECOMMENDATION")
    print("="*60)
    print(recommendation)


if __name__ == "__main__":
    user_prompt = (
        "Give the list of top 5 Equity large cap funds which has a return of >14% "
        "over the last 3 years. The funds should at least have an AUM >5000cr. "
        "Compare these funds against their corresponding NIFTY index and plot their "
        "performance in a graph. At the end give your recommendation for the best "
        "fund to invest in for a time horizon of 3 years"
    )
    run_agent(user_prompt)
