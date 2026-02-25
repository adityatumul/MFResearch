import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import pandas as pd
import os
from tools.market_tools import normalize_to_100

def plot_fund_vs_index(nav_data: dict, index_data: pd.DataFrame,
                       fund_names: dict, index_name: str,
                       output_path: str = "output/performance_chart.png",
                       show: bool = False, save: bool = True):
    """
    Plot normalized NAV of top funds vs benchmark index.

    Args:
        nav_data: Dict mapping scheme_code -> pd.Series of NAV values.
        index_data: DataFrame with 'index_nav' column (indexed by date).
        fund_names: Dict mapping scheme_code -> fund name string.
        index_name: Name of benchmark index for label.
        output_path: File path to save chart (if save=True).
        show: If True, display chart interactively (default False for library use).
        save: If True, save chart to output_path (default True).

    Returns:
        None

    Raises:
        ValueError: If nav_data or index_data is empty.
    """
    if not nav_data:
        raise ValueError("nav_data cannot be empty")

    # Create output directory if needed
    if save and output_path:
        dirname = os.path.dirname(output_path)
        if dirname:  # Only create if dirname is not empty string
            os.makedirs(dirname, exist_ok=True)

    fig, ax = plt.subplots(figsize=(14, 7))

    # Plot each fund, skipping empty series
    for code, nav_series in nav_data.items():
        try:
            normalized = normalize_to_100(nav_series)
            label = fund_names.get(code, code)
            ax.plot(normalized.index, normalized.values, linewidth=1.8, label=label)
        except ValueError as e:
            print(f"Warning: Skipping fund {code}: {e}")
            continue

    # Plot index
    if len(index_data) > 0:
        try:
            index_series = index_data["index_nav"].dropna()
            if len(index_series) > 0:
                normalized_index = normalize_to_100(index_series)
                ax.plot(normalized_index.index, normalized_index.values,
                        linewidth=2.5, linestyle="--", color="black", label=f"{index_name} (Benchmark)")
        except Exception as e:
            print(f"Warning: Could not plot index: {e}")

    ax.set_title("Top Mutual Funds vs Benchmark Index (Normalized to 100)", fontsize=14)
    ax.set_xlabel("Date")
    ax.set_ylabel("Normalized NAV (Base = 100)")
    ax.legend(loc="upper left", fontsize=8)
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b '%y"))
    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=3))
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.grid(alpha=0.3)

    # Save as PNG (if requested)
    if save and output_path:
        plt.savefig(output_path, dpi=150)
        print(f"Chart saved to {output_path}")

    # Display only if explicitly requested
    if show:
        plt.show()
    else:
        plt.close(fig)  # Clean up to avoid memory leaks in batch processing
