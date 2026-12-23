
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

# ==========================================
# 1. PROJECT PATHS
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

INPUT_FILE = (
    PROJECT_ROOT
    / "outputs"
    / "product_profitability.csv"
)

OUTPUT_DIR = PROJECT_ROOT / "outputs"


# ==========================================
# 2. LOAD PRODUCT PROFITABILITY DATA
# ==========================================

def load_data():

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"File not found: {INPUT_FILE}"
        )

    df = pd.read_csv(INPUT_FILE)

    required_columns = [
        "Product ID",
        "Product Name",
        "Division",
        "Total_Sales"
    ]

    missing = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing:
        raise ValueError(
            f"Missing columns: {missing}"
        )

    print("Product profitability data loaded.")

    return df


# ==========================================
# 3. CALCULATE REVENUE PARETO ANALYSIS
# ==========================================

def calculate_revenue_pareto(df):

    df = df.copy()

    df["Total_Sales"] = pd.to_numeric(
        df["Total_Sales"],
        errors="coerce"
    )

    df = df.dropna(
        subset=[
            "Product ID",
            "Product Name",
            "Total_Sales"
        ]
    )

    if df["Product ID"].duplicated().any():
        raise ValueError(
            "Duplicate Product IDs found in input."
        )

    # Sort products by revenue
    df = df.sort_values(
        "Total_Sales",
        ascending=False
    ).reset_index(drop=True)

    total_revenue = df["Total_Sales"].sum()

    if total_revenue <= 0:
        raise ValueError(
            "Total revenue must be positive."
        )

    # Calculate revenue contribution
    df["Revenue_Contribution_Percent"] = (
        df["Total_Sales"]
        / total_revenue
    ) * 100

    # Calculate cumulative revenue
    df["Cumulative_Revenue"] = (
        df["Total_Sales"].cumsum()
    )

    # Calculate cumulative revenue percentage
    df["Cumulative_Revenue_Percent"] = (
        df["Cumulative_Revenue"]
        / total_revenue
    ) * 100

    # Product ranking
    df["Revenue_Pareto_Rank"] = range(
        1, len(df) + 1
    )

    # Identify products contributing up to 80%
    df["Revenue_80_Percent_Group"] = (
        df["Cumulative_Revenue_Percent"].shift(
            1, fill_value=0
        ) < 80
    )

    return df, total_revenue


# ==========================================
# 4. GENERATE REVENUE PARETO SUMMARY
# ==========================================

def create_summary(df, total_revenue):

    selected = df[
        df["Revenue_80_Percent_Group"]
    ]

    summary = pd.DataFrame([{
        "Total_Products": len(df),
        "Total_Revenue": total_revenue,
        "Products_Contributing_To_80_Percent":
            len(selected),
        "Actual_Revenue_Contribution_Percent":
            selected["Revenue_Contribution_Percent"].sum(),
        "Product_Count_Percent":
            len(selected) / len(df) * 100,
        "Top_Revenue_Product":
            df.iloc[0]["Product Name"],
        "Top_Product_Revenue":
            df.iloc[0]["Total_Sales"]
    }])

    return summary


# ==========================================
# 5. CREATE REVENUE PARETO CHART
# ==========================================

def create_revenue_pareto_chart(df):

    fig, ax1 = plt.subplots(figsize=(14, 7))

    x = range(len(df))

    # Left axis: Revenue bars
    bars = ax1.bar(
        x,
        df["Total_Sales"],
        color="steelblue",
        label="Total Revenue"
    )

    ax1.set_xlabel("Products")
    ax1.set_ylabel(
        "Total Revenue",
        color="steelblue"
    )

    ax1.tick_params(
        axis="y",
        labelcolor="steelblue"
    )

    # Right axis: Cumulative revenue percentage
    ax2 = ax1.twinx()

    line, = ax2.plot(
        x,
        df["Cumulative_Revenue_Percent"],
        marker="o",
        color="red",
        linewidth=2,
        label="Cumulative Revenue %"
    )

    # 80% threshold
    threshold = ax2.axhline(
        y=80,
        color="green",
        linestyle="--",
        linewidth=2,
        label="80% Revenue Threshold"
    )

    ax2.set_ylabel(
        "Cumulative Revenue Percentage (%)"
    )

    ax2.set_ylim(0, 110)

    # Product names
    ax1.set_xticks(list(x))

    ax1.set_xticklabels(
        df["Product Name"],
        rotation=60,
        ha="right"
    )

    plt.title(
        "CandyProfit Analytics - Revenue Pareto Analysis"
    )

    # Combined legend
    ax1.legend(
        [bars, line, threshold],
        [
            "Total Revenue",
            "Cumulative Revenue %",
            "80% Revenue Threshold"
        ],
        loc="upper left"
    )

    ax1.grid(
        axis="y",
        alpha=0.3
    )

    plt.tight_layout()

    chart_file = (
        OUTPUT_DIR / "revenue_pareto_chart.png"
    )

    plt.savefig(
        chart_file,
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()

    print(
        "Revenue Pareto chart saved:",
        chart_file
    )


# ==========================================
# 6. SAVE OUTPUT FILES
# ==========================================

def save_results(df, summary):

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    detail_file = (
        OUTPUT_DIR / "product_revenue_pareto.csv"
    )

    summary_file = (
        OUTPUT_DIR / "revenue_pareto_summary.csv"
    )

    df.to_csv(
        detail_file,
        index=False
    )

    summary.to_csv(
        summary_file,
        index=False
    )

    print("\nREVENUE PARETO OUTPUT FILES CREATED")

    print(detail_file)
    print(summary_file)


# ==========================================
# 7. MAIN PROGRAM
# ==========================================

if __name__ == "__main__":

    print("\n")
    print("=" * 55)
    print("       CANDYPROFIT ANALYTICS")
    print("          REVENUE PARETO ANALYSIS")
    print("=" * 55)

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    data = load_data()

    pareto_data, total_revenue = (
        calculate_revenue_pareto(data)
    )

    summary = create_summary(
        pareto_data,
        total_revenue
    )

    save_results(
        pareto_data,
        summary
    )

    create_revenue_pareto_chart(
        pareto_data
    )

    print("\nREVENUE PARETO SUMMARY")

    print(
        summary.to_string(index=False)
    )

    print("\nPRODUCT REVENUE CONTRIBUTION")

    print(
        pareto_data[
            [
                "Revenue_Pareto_Rank",
                "Product Name",
                "Total_Sales",
                "Revenue_Contribution_Percent",
                "Cumulative_Revenue_Percent",
                "Revenue_80_Percent_Group"
            ]
        ].to_string(index=False)
    )

    print(
        "\nRevenue Pareto analysis completed successfully."
    )
