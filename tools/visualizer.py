import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import pandas as pd
import os

def plot_fund_vs_index(nav_data: dict, index_data: pd.DataFrame,
                       fund_names: dict, index_name: str,
                       output_path: str = "output/performance_chart.png"):
    """Plot normalized NAV of top funds vs benchmark index"""

    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    fig, ax = plt.subplots(figsize=(14, 7))

    # Plot each fund
    for code, nav_series in nav_data.items():
        normalized = (nav_series / nav_series.iloc[0]) * 100
        label = fund_names.get(code, code)
        ax.plot(normalized.index, normalized.values, linewidth=1.8, label=label)

    # Plot index
    if not index_data.empty:
        index_series = index_data["index_nav"].dropna()
        normalized_index = (index_series / index_series.iloc[0]) * 100
        ax.plot(normalized_index.index, normalized_index.values,
                linewidth=2.5, linestyle="--", color="black", label=f"{index_name} (Benchmark)")

    ax.set_title("Top Mutual Funds vs Benchmark Index (Normalized to 100)", fontsize=14)
    ax.set_xlabel("Date")
    ax.set_ylabel("Normalized NAV (Base = 100)")
    ax.legend(loc="upper left", fontsize=8)
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b '%y"))
    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=3))
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.grid(alpha=0.3)

    # Save as PNG
    plt.savefig(output_path, dpi=150)
    print(f"Chart saved to {output_path}")

    # Display in PyCharm
    plt.show()